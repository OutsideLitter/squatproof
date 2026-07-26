from typing import List, Optional, Sequence, Tuple

import cv2
import mediapipe as mp

from .geometry import angle, distance, torso_angle_from_vertical
from .models import FrameSignal, Point


LEFT_SIDE = (11, 23, 25, 27, 29, 31)
RIGHT_SIDE = (12, 24, 26, 28, 30, 32)


class PoseEngine:
    def __init__(self) -> None:
        self._pose = mp.solutions.pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=False,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    def process(self, frame) -> List[Point]:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self._pose.process(rgb)
        if not result.pose_landmarks:
            return []
        return [
            Point(float(item.x), float(item.y), float(item.visibility))
            for item in result.pose_landmarks.landmark
        ]

    def close(self) -> None:
        self._pose.close()


def choose_visible_side(frames: Sequence[Sequence[Point]]) -> str:
    def score(indices: Tuple[int, ...]) -> float:
        values = [
            points[index].visibility
            for points in frames
            if len(points) == 33
            for index in indices
        ]
        return sum(values) / len(values) if values else 0.0

    return "left" if score(LEFT_SIDE) >= score(RIGHT_SIDE) else "right"


def build_signal(
    frame_index: int,
    fps: float,
    points: Sequence[Point],
    side: str,
    minimum_visibility: float,
    bar_x: Optional[float],
    bar_tracking: bool,
) -> FrameSignal:
    indices = LEFT_SIDE if side == "left" else RIGHT_SIDE
    if len(points) != 33:
        return FrameSignal(
            frame_index,
            frame_index / fps,
            None,
            None,
            None,
            None,
            None,
            None,
            0.0,
            bar_x,
            bar_tracking,
            points,
        )

    shoulder, hip, knee, ankle, heel, foot = [points[index] for index in indices]
    confidence = sum(point.visibility for point in (shoulder, hip, knee, ankle, heel, foot)) / 6
    visible = all(
        point.visibility >= minimum_visibility for point in (shoulder, hip, knee, ankle, foot)
    )
    knee_angle = torso_length = torso_angle = foot_length = None
    if visible:
        try:
            knee_angle = angle(hip, knee, ankle)
            torso_length = distance(shoulder, hip)
            torso_angle = torso_angle_from_vertical(shoulder, hip)
            foot_length = distance(heel, foot)
        except ValueError:
            pass

    return FrameSignal(
        frame_index=frame_index,
        timestamp=frame_index / fps,
        knee_angle=knee_angle,
        hip_y=hip.y if visible else None,
        knee_y=knee.y if visible else None,
        torso_length=torso_length,
        torso_angle=torso_angle,
        foot_length=foot_length,
        pose_confidence=confidence,
        bar_x=bar_x,
        bar_tracking=bar_tracking,
        landmarks=points,
    )

