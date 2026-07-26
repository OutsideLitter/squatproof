import subprocess
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import cv2
import yaml

from .bar_tracker import BarTracker
from .evaluator import evaluate
from .models import AnalysisResult, FrameSignal, Point, RepResult
from .pose_engine import build_signal, choose_visible_side
from .pose_engine import PoseEngine
from .serialization import result_to_dict
from ..ffmpeg import ffmpeg_executable
from ..storage import write_json


ProgressCallback = Callable[[int, str], None]

POSE_CONNECTIONS = (
    (11, 12),
    (11, 23),
    (12, 24),
    (23, 24),
    (11, 13),
    (13, 15),
    (12, 14),
    (14, 16),
    (23, 25),
    (25, 27),
    (27, 29),
    (29, 31),
    (24, 26),
    (26, 28),
    (28, 30),
    (30, 32),
)


def load_config(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _phase_for_frame(frame_index: int, reps: List[RepResult], fps: float) -> Tuple[str, int]:
    for rep in reps:
        start = int(round(rep.start_time * fps))
        bottom = int(round(rep.bottom_time * fps))
        end = int(round(rep.end_time * fps))
        if start <= frame_index <= end:
            if frame_index < bottom:
                return "Descent", rep.number
            if frame_index == bottom:
                return "Bottom", rep.number
            return "Ascent", rep.number
    return "Ready", 0


def _draw_frame(
    frame,
    signal: FrameSignal,
    result: AnalysisResult,
    bar_box: Optional[Tuple[float, float, float, float]],
    bar_trail: List[Tuple[int, int]],
) -> None:
    height, width = frame.shape[:2]
    points = signal.landmarks
    for start, end in POSE_CONNECTIONS:
        if len(points) != 33:
            break
        a, b = points[start], points[end]
        if min(a.visibility, b.visibility) < 0.4:
            continue
        cv2.line(
            frame,
            (int(a.x * width), int(a.y * height)),
            (int(b.x * width), int(b.y * height)),
            (64, 220, 176),
            3,
            cv2.LINE_AA,
        )
    for point in points:
        if point.visibility >= 0.4:
            cv2.circle(frame, (int(point.x * width), int(point.y * height)), 4, (245, 245, 245), -1)

    if bar_box is not None:
        x, y, box_width, box_height = [int(value) for value in bar_box]
        cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), (60, 190, 255), 2)
        bar_trail.append((x + box_width // 2, y + box_height // 2))
    if len(bar_trail) > 1:
        for first, second in zip(bar_trail[-180:-1], bar_trail[-179:]):
            cv2.line(frame, first, second, (60, 190, 255), 2, cv2.LINE_AA)

    phase, rep_number = _phase_for_frame(signal.frame_index, result.reps, result.fps)
    label = "Rep %d  %s" % (rep_number, phase) if rep_number else phase
    knee = "--" if signal.knee_angle is None else "%.0f deg" % signal.knee_angle
    cv2.rectangle(frame, (18, 18), (330, 105), (17, 24, 39), -1)
    cv2.putText(frame, label, (34, 54), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(
        frame,
        "Knee: %s  Conf: %.0f%%" % (knee, signal.pose_confidence * 100),
        (34, 86),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (185, 196, 213),
        1,
    )


def _encode_h264(source: Path, destination: Path) -> None:
    command = [
        ffmpeg_executable(),
        "-y",
        "-i",
        str(source),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "22",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(destination),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=240)
    if result.returncode != 0:
        raise RuntimeError("标注视频编码失败。")


def run_analysis(
    video_path: Path,
    output_directory: Path,
    bounding_box: Tuple[float, float, float, float],
    config_path: Path,
    progress: ProgressCallback,
) -> Dict[str, Any]:
    output_directory.mkdir(parents=True, exist_ok=True)
    config = load_config(config_path)
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError("无法打开标准化视频。")
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 30)
    total_frames = max(1, int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 1))
    ok, first_frame = capture.read()
    if not ok:
        capture.release()
        raise ValueError("视频没有可分析帧。")

    progress(3, "正在初始化姿态和杠铃跟踪")
    tracker = BarTracker(first_frame, bounding_box)
    pose_engine = PoseEngine()
    landmarks_per_frame: List[List[Point]] = []
    bars: List[Tuple[Optional[float], bool, Optional[Tuple[float, float, float, float]]]] = []
    frame_index = 0
    frame = first_frame
    try:
        while True:
            landmarks_per_frame.append(pose_engine.process(frame))
            if frame_index == 0:
                bar_x, tracking = tracker.first()
            else:
                bar_x, tracking = tracker.update(frame)
            bars.append((bar_x, tracking, tracker.current_box))
            frame_index += 1
            if frame_index % 10 == 0:
                progress(min(58, 5 + int(frame_index / total_frames * 53)), "正在提取动作轨迹")
            ok, frame = capture.read()
            if not ok:
                break
    finally:
        pose_engine.close()
        capture.release()

    visible_side = choose_visible_side(landmarks_per_frame)
    signals = [
        build_signal(
            index,
            fps,
            points,
            visible_side,
            float(config["pose"]["minimum_visibility"]),
            bars[index][0],
            bars[index][1],
        )
        for index, points in enumerate(landmarks_per_frame)
    ]
    progress(62, "正在分段并计算逐次指标")
    result = evaluate(signals, fps, config, visible_side)

    evidence_directory = output_directory / "evidence"
    evidence_directory.mkdir(exist_ok=True)
    bottom_by_frame = {
        int(round(rep.bottom_time * fps)): rep
        for rep in result.reps
    }
    temporary_video = output_directory / "annotated.raw.mp4"
    final_video = output_directory / "annotated.mp4"
    capture = cv2.VideoCapture(str(video_path))
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(
        str(temporary_video),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height),
    )
    if not writer.isOpened():
        capture.release()
        raise RuntimeError("无法创建标注视频。")

    bar_trail: List[Tuple[int, int]] = []
    frame_index = 0
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        _draw_frame(frame, signals[frame_index], result, bars[frame_index][2], bar_trail)
        writer.write(frame)
        rep = bottom_by_frame.get(frame_index)
        if rep is not None:
            filename = "rep-%02d-bottom.jpg" % rep.number
            cv2.imwrite(
                str(evidence_directory / filename),
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, 90],
            )
            rep.evidence_image = filename
        frame_index += 1
        if frame_index % 20 == 0:
            progress(min(88, 66 + int(frame_index / total_frames * 22)), "正在生成证据画面")
    capture.release()
    writer.release()

    progress(90, "正在编码标注视频")
    _encode_h264(temporary_video, final_video)
    temporary_video.unlink(missing_ok=True)
    report = result_to_dict(result)
    write_json(output_directory / "report.json", report)
    progress(100, "分析完成")
    return report
