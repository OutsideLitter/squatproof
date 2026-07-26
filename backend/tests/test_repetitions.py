from squatproof.analysis.models import FrameSignal
from squatproof.analysis.repetitions import segment_repetitions


CONFIG = {
    "standing_knee_angle": 150,
    "descent_knee_angle": 145,
    "minimum_range_degrees": 45,
    "minimum_duration_seconds": 0.5,
    "maximum_duration_seconds": 8,
    "smoothing_window": 1,
}


def signal(index, angle):
    return FrameSignal(index, index / 10, angle, None, None, None, None, None, 1)


def test_segments_one_complete_squat():
    angles = [160, 158, 140, 120, 95, 110, 135, 151, 158]
    reps = segment_repetitions([signal(i, value) for i, value in enumerate(angles)], 10, CONFIG)
    assert len(reps) == 1
    assert reps[0].bottom_index == 4


def test_ignores_partial_range():
    angles = [160, 150, 140, 130, 140, 151, 160]
    reps = segment_repetitions([signal(i, value) for i, value in enumerate(angles)], 10, CONFIG)
    assert reps == []


def test_requires_standing_before_a_rep():
    angles = [100, 110, 130, 151, 160]
    reps = segment_repetitions([signal(i, value) for i, value in enumerate(angles)], 10, CONFIG)
    assert reps == []
