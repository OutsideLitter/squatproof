import math
from typing import Iterable, List, Optional

from .models import Point


def distance(a: Point, b: Point) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def angle(a: Point, vertex: Point, c: Point) -> float:
    """Return the smaller angle ABC in degrees."""
    v1 = (a.x - vertex.x, a.y - vertex.y)
    v2 = (c.x - vertex.x, c.y - vertex.y)
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 <= 1e-9 or n2 <= 1e-9:
        raise ValueError("Cannot calculate an angle from coincident points")
    cosine = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
    return math.degrees(math.acos(cosine))


def torso_angle_from_vertical(shoulder: Point, hip: Point) -> float:
    """Absolute torso inclination from the image's vertical axis."""
    return math.degrees(math.atan2(abs(shoulder.x - hip.x), abs(shoulder.y - hip.y)))


def mean(values: Iterable[Optional[float]]) -> Optional[float]:
    present = [value for value in values if value is not None]
    return sum(present) / len(present) if present else None


def moving_average(values: List[Optional[float]], window: int) -> List[Optional[float]]:
    if window <= 1:
        return list(values)
    radius = window // 2
    result: List[Optional[float]] = []
    for index in range(len(values)):
        begin = max(0, index - radius)
        end = min(len(values), index + radius + 1)
        result.append(mean(values[begin:end]))
    return result


def coefficient_of_variation(values: Iterable[float]) -> Optional[float]:
    items = list(values)
    if len(items) < 2:
        return None
    average = sum(items) / len(items)
    if abs(average) <= 1e-9:
        return None
    variance = sum((item - average) ** 2 for item in items) / len(items)
    return math.sqrt(variance) / abs(average)

