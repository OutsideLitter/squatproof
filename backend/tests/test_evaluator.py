from squatproof.analysis.evaluator import evaluate
from squatproof.analysis.models import FrameSignal


CONFIG = {
    "version": "test",
    "pose": {"conclusion_confidence": 0.65, "smoothing_window": 1},
    "repetition": {
        "standing_knee_angle": 150,
        "descent_knee_angle": 145,
        "minimum_range_degrees": 45,
        "minimum_duration_seconds": 0.5,
        "maximum_duration_seconds": 8,
    },
    "depth": {"hip_to_knee_torso_ratio": -0.05},
    "consistency": {"torso_drift_degrees": 8, "tempo_deviation_ratio": 0.25},
    "bar": {"horizontal_excursion_foot_lengths": 0.2, "minimum_tracking_ratio": 0.7},
}


def make_signal(index, knee_angle, confidence=0.9, bar_x=0.5):
    return FrameSignal(
        frame_index=index,
        timestamp=index / 10,
        knee_angle=knee_angle,
        hip_y=0.7 if knee_angle < 110 else 0.4,
        knee_y=0.68,
        torso_length=0.25,
        torso_angle=25,
        foot_length=0.15,
        pose_confidence=confidence,
        bar_x=bar_x,
        bar_tracking=True,
    )


def test_evaluator_produces_evidence_based_rep():
    angles = [160, 158, 140, 120, 95, 110, 135, 151, 158]
    result = evaluate([make_signal(i, value) for i, value in enumerate(angles)], 10, CONFIG, "left")
    assert result.rep_count == 1
    assert result.reps[0].metrics["bottom_knee_angle_degrees"] == 95
    assert result.reps[0].observations[0].code == "depth_reached"


def test_low_confidence_suppresses_form_conclusion():
    angles = [160, 158, 140, 120, 95, 110, 135, 151, 158]
    result = evaluate(
        [make_signal(i, value, confidence=0.4) for i, value in enumerate(angles)],
        10,
        CONFIG,
        "right",
    )
    assert [item.code for item in result.reps[0].observations] == ["low_confidence"]
