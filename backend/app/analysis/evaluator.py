from typing import Any, Dict, List, Mapping, Optional, Tuple

from .geometry import coefficient_of_variation, mean
from .models import AnalysisResult, FrameSignal, Observation, RepResult
from .repetitions import segment_repetitions


def _rounded(value: Optional[float], digits: int = 2) -> Optional[float]:
    return round(value, digits) if value is not None else None


def evaluate(
    signals: List[FrameSignal],
    fps: float,
    config: Mapping[str, Any],
    visible_side: str,
) -> AnalysisResult:
    rep_cfg = dict(config["repetition"])
    rep_cfg["smoothing_window"] = config["pose"]["smoothing_window"]
    windows = segment_repetitions(signals, fps, rep_cfg)
    confidence_threshold = float(config["pose"]["conclusion_confidence"])
    depth_threshold = float(config["depth"]["hip_to_knee_torso_ratio"])
    bar_threshold = float(config["bar"]["horizontal_excursion_foot_lengths"])
    minimum_bar_tracking = float(config["bar"]["minimum_tracking_ratio"])

    rep_results: List[RepResult] = []
    for number, window in enumerate(windows, start=1):
        frames = signals[window.start_index : window.end_index + 1]
        bottom = signals[window.bottom_index]
        confidence = mean(frame.pose_confidence for frame in frames) or 0.0
        duration = frames[-1].timestamp - frames[0].timestamp
        eccentric = max(0.0, bottom.timestamp - frames[0].timestamp)
        concentric = max(0.0, frames[-1].timestamp - bottom.timestamp)
        knee_min = min(
            (frame.knee_angle for frame in frames if frame.knee_angle is not None),
            default=None,
        )

        depth_ratio: Optional[float] = None
        if (
            bottom.hip_y is not None
            and bottom.knee_y is not None
            and bottom.torso_length is not None
            and bottom.torso_length > 1e-6
        ):
            depth_ratio = (bottom.hip_y - bottom.knee_y) / bottom.torso_length

        torso_bottom = bottom.torso_angle
        bar_frames = [frame for frame in frames if frame.bar_tracking and frame.bar_x is not None]
        bar_tracking_ratio = len(bar_frames) / max(1, len(frames))
        foot_length = mean(frame.foot_length for frame in frames)
        bar_excursion: Optional[float] = None
        if bar_tracking_ratio >= minimum_bar_tracking and foot_length and foot_length > 1e-6:
            xs = [frame.bar_x for frame in bar_frames if frame.bar_x is not None]
            bar_excursion = (max(xs) - min(xs)) / foot_length

        observations: List[Observation] = []
        if confidence >= confidence_threshold:
            if depth_ratio is not None:
                if depth_ratio >= depth_threshold:
                    observations.append(
                        Observation(
                            "depth_reached",
                            "positive",
                            "达到参考深度",
                            "髋关节中心在最低点达到膝关节中心附近或更低。该指标是二维近似值。",
                            bottom.timestamp,
                            _rounded(depth_ratio),
                            depth_threshold,
                        )
                    )
                else:
                    observations.append(
                        Observation(
                            "depth_short",
                            "attention",
                            "深度低于参考线",
                            "最低点的髋关节中心仍高于膝关节参考线，可结合负重和训练目标复核。",
                            bottom.timestamp,
                            _rounded(depth_ratio),
                            depth_threshold,
                        )
                    )
            if bar_excursion is not None and bar_excursion > bar_threshold:
                observations.append(
                    Observation(
                        "bar_excursion",
                        "attention",
                        "杠铃水平移动较明显",
                        "本次杠铃水平范围超过默认参考值，请查看轨迹叠加确认是否由跟踪漂移造成。",
                        bottom.timestamp,
                        _rounded(bar_excursion),
                        bar_threshold,
                    )
                )
        else:
            observations.append(
                Observation(
                    "low_confidence",
                    "unavailable",
                    "本次测量置信度不足",
                    "关键点存在遮挡或人物未完整入镜，因此不生成动作建议。",
                    bottom.timestamp,
                    _rounded(confidence),
                    confidence_threshold,
                )
            )

        rep_results.append(
            RepResult(
                number=number,
                start_time=_rounded(frames[0].timestamp) or 0.0,
                bottom_time=_rounded(bottom.timestamp) or 0.0,
                end_time=_rounded(frames[-1].timestamp) or 0.0,
                confidence=_rounded(confidence) or 0.0,
                metrics={
                    "duration_seconds": _rounded(duration),
                    "eccentric_seconds": _rounded(eccentric),
                    "concentric_seconds": _rounded(concentric),
                    "bottom_knee_angle_degrees": _rounded(knee_min, 1),
                    "bottom_torso_angle_degrees": _rounded(torso_bottom, 1),
                    "depth_torso_ratio": _rounded(depth_ratio),
                    "bar_excursion_foot_lengths": _rounded(bar_excursion),
                    "bar_tracking_ratio": _rounded(bar_tracking_ratio),
                },
                observations=observations,
            )
        )

    summary: List[Observation] = []
    confident_reps = [rep for rep in rep_results if rep.confidence >= confidence_threshold]
    torso_values = [
        rep.metrics["bottom_torso_angle_degrees"]
        for rep in confident_reps
        if rep.metrics["bottom_torso_angle_degrees"] is not None
    ]
    if len(torso_values) >= 2:
        torso_range = max(torso_values) - min(torso_values)
        if torso_range > float(config["consistency"]["torso_drift_degrees"]):
            summary.append(
                Observation(
                    "torso_consistency",
                    "attention",
                    "各次躯干角度差异较大",
                    "最低点躯干角度的变化超过默认参考值，请结合负重和疲劳情况查看后几次动作。",
                    confident_reps[-1].bottom_time,
                    _rounded(torso_range, 1),
                    float(config["consistency"]["torso_drift_degrees"]),
                )
            )

    durations = [
        rep.metrics["duration_seconds"]
        for rep in confident_reps
        if rep.metrics["duration_seconds"] is not None
    ]
    tempo_cv = coefficient_of_variation(durations)
    if tempo_cv is not None and tempo_cv > float(config["consistency"]["tempo_deviation_ratio"]):
        summary.append(
            Observation(
                "tempo_consistency",
                "attention",
                "动作节奏波动较大",
                "各次完整动作时长的离散程度超过默认参考值。",
                confident_reps[-1].bottom_time,
                _rounded(tempo_cv),
                float(config["consistency"]["tempo_deviation_ratio"]),
            )
        )

    average_confidence = mean(rep.confidence for rep in rep_results) or 0.0
    warnings: List[str] = []
    if not rep_results:
        warnings.append("未识别出完整动作。请确保视频从站立位开始并回到完全站立。")
    if rep_results and not any(
        rep.metrics["bar_tracking_ratio"] is not None
        and rep.metrics["bar_tracking_ratio"] >= minimum_bar_tracking
        for rep in rep_results
    ):
        warnings.append("杠铃跟踪质量不足，报告未对杠铃轨迹下结论。")

    return AnalysisResult(
        config_version=str(config["version"]),
        duration=_rounded(signals[-1].timestamp if signals else 0.0) or 0.0,
        fps=_rounded(fps) or fps,
        frame_count=len(signals),
        visible_side=visible_side,
        confidence=_rounded(average_confidence) or 0.0,
        rep_count=len(rep_results),
        reps=rep_results,
        summary=summary,
        unavailable=[
            "侧面单机位无法可靠判断膝外翻。",
            "二维人体关键点不足以判断腰椎弯曲或受伤风险。",
            "本报告不是医疗诊断，也不替代专业教练现场评估。",
        ],
        warnings=warnings,
    )

