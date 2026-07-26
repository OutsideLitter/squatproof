import json
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any, Dict

import cv2

from .ffmpeg import ffmpeg_executable
from .settings import DATA_DIR, MAX_DURATION_SECONDS, MIN_DURATION_SECONDS, RETENTION_SECONDS


class VideoValidationError(ValueError):
    pass


def write_json(path: Path, value: Dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def cleanup_expired() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cutoff = time.time() - RETENTION_SECONDS
    for group in ("videos", "analyses"):
        root = DATA_DIR / group
        root.mkdir(parents=True, exist_ok=True)
        for child in root.iterdir():
            try:
                if child.is_dir() and child.stat().st_mtime < cutoff:
                    shutil.rmtree(child)
            except FileNotFoundError:
                continue


def video_directory(video_id: str) -> Path:
    return DATA_DIR / "videos" / video_id


def analysis_directory(analysis_id: str) -> Path:
    return DATA_DIR / "analyses" / analysis_id


def normalize_video(source: Path, destination: Path) -> None:
    command = [
        ffmpeg_executable(),
        "-y",
        "-i",
        str(source),
        "-map",
        "0:v:0",
        "-an",
        "-vf",
        "fps=30",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(destination),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=240)
    if result.returncode != 0:
        raise VideoValidationError("视频无法解码或转码，请尝试导出为标准 MP4。")


def probe_video(path: Path) -> Dict[str, Any]:
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise VideoValidationError("无法读取视频。")
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    duration = frame_count / fps if fps > 0 else 0
    ok, first_frame = capture.read()
    capture.release()
    if not ok or width <= 0 or height <= 0 or duration <= 0:
        raise VideoValidationError("视频中没有可分析的画面。")
    if duration < MIN_DURATION_SECONDS or duration > MAX_DURATION_SECONDS:
        raise VideoValidationError(
            "视频时长需在 %d–%d 秒之间。" % (MIN_DURATION_SECONDS, MAX_DURATION_SECONDS)
        )
    return {
        "fps": round(fps, 2),
        "frame_count": frame_count,
        "width": width,
        "height": height,
        "duration": round(duration, 2),
        "_first_frame": first_frame,
    }


def create_video(source: Path, original_name: str) -> Dict[str, Any]:
    video_id = uuid.uuid4().hex
    directory = video_directory(video_id)
    directory.mkdir(parents=True, exist_ok=False)
    normalized = directory / "video.mp4"
    try:
        normalize_video(source, normalized)
        metadata = probe_video(normalized)
        first_frame = metadata.pop("_first_frame")
        preview = directory / "preview.jpg"
        if not cv2.imwrite(str(preview), first_frame, [cv2.IMWRITE_JPEG_QUALITY, 90]):
            raise VideoValidationError("无法生成视频预览。")
        metadata.update({"id": video_id, "original_name": original_name})
        write_json(directory / "metadata.json", metadata)
        return metadata
    except Exception:
        shutil.rmtree(directory, ignore_errors=True)
        raise


def get_video_metadata(video_id: str) -> Dict[str, Any]:
    path = video_directory(video_id) / "metadata.json"
    if not path.exists():
        raise FileNotFoundError(video_id)
    return read_json(path)
