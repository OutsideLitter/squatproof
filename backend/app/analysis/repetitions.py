from typing import List, Mapping, Optional

from .geometry import moving_average
from .models import FrameSignal, RepWindow


def segment_repetitions(
    signals: List[FrameSignal],
    fps: float,
    config: Mapping[str, float],
) -> List[RepWindow]:
    """Segment squat repetitions using a hysteresis state machine."""
    if not signals or fps <= 0:
        return []

    angles = moving_average(
        [signal.knee_angle for signal in signals],
        int(config.get("smoothing_window", 5)),
    )
    standing = float(config["standing_knee_angle"])
    descent = float(config["descent_knee_angle"])
    minimum_range = float(config["minimum_range_degrees"])
    minimum_frames = max(1, int(float(config["minimum_duration_seconds"]) * fps))
    maximum_frames = max(minimum_frames, int(float(config["maximum_duration_seconds"]) * fps))

    ready = False
    start: Optional[int] = None
    bottom: Optional[int] = None
    minimum_angle = 181.0
    reps: List[RepWindow] = []

    for index, value in enumerate(angles):
        if value is None:
            continue
        if start is None:
            if value >= standing:
                ready = True
            elif ready and value < descent:
                start = max(0, index - 1)
                bottom = index
                minimum_angle = value
            continue

        if value < minimum_angle:
            minimum_angle = value
            bottom = index

        elapsed = index - start
        if value >= standing:
            motion_range = standing - minimum_angle
            if minimum_frames <= elapsed <= maximum_frames and motion_range >= minimum_range:
                reps.append(RepWindow(start, bottom if bottom is not None else index, index))
            start = None
            bottom = None
            minimum_angle = 181.0
            ready = True
        elif elapsed > maximum_frames:
            start = None
            bottom = None
            minimum_angle = 181.0
            ready = value >= standing

    return reps

