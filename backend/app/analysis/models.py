from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Point:
    x: float
    y: float
    visibility: float = 1.0


@dataclass
class FrameSignal:
    frame_index: int
    timestamp: float
    knee_angle: Optional[float]
    hip_y: Optional[float]
    knee_y: Optional[float]
    torso_length: Optional[float]
    torso_angle: Optional[float]
    foot_length: Optional[float]
    pose_confidence: float
    bar_x: Optional[float] = None
    bar_tracking: bool = False
    landmarks: Sequence[Point] = field(default_factory=list)


@dataclass(frozen=True)
class RepWindow:
    start_index: int
    bottom_index: int
    end_index: int


@dataclass
class Observation:
    code: str
    level: str
    title: str
    detail: str
    timestamp: float
    measured: Optional[float] = None
    threshold: Optional[float] = None


@dataclass
class RepResult:
    number: int
    start_time: float
    bottom_time: float
    end_time: float
    confidence: float
    metrics: Dict[str, Optional[float]]
    observations: List[Observation]
    evidence_image: Optional[str] = None


@dataclass
class AnalysisResult:
    config_version: str
    duration: float
    fps: float
    frame_count: int
    visible_side: str
    confidence: float
    rep_count: int
    reps: List[RepResult]
    summary: List[Observation]
    unavailable: List[str]
    warnings: List[str]

