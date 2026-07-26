import math

from squatproof.analysis.geometry import (
    angle,
    coefficient_of_variation,
    moving_average,
    torso_angle_from_vertical,
)
from squatproof.analysis.models import Point


def test_angle_for_right_angle():
    assert angle(Point(1, 0), Point(0, 0), Point(0, 1)) == 90


def test_torso_angle_from_vertical():
    assert torso_angle_from_vertical(Point(0, 0), Point(0, 1)) == 0
    assert math.isclose(torso_angle_from_vertical(Point(1, 0), Point(0, 1)), 45)


def test_moving_average_keeps_missing_values_from_poisoning_window():
    assert moving_average([10, None, 20], 3) == [10, 15, 20]


def test_coefficient_of_variation():
    assert coefficient_of_variation([2, 2, 2]) == 0
