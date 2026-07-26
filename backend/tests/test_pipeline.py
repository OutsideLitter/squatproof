from squatproof.analysis.models import RepResult
from squatproof.analysis.pipeline import _phase_for_frame


def make_rep() -> RepResult:
    return RepResult(
        number=1,
        start_time=1.0,
        bottom_time=2.0,
        end_time=3.0,
        confidence=1.0,
        metrics={},
        observations=[],
    )


def test_video_phase_labels_are_opencv_safe_ascii():
    rep = make_rep()

    assert _phase_for_frame(0, [rep], 10) == ("Ready", 0)
    assert _phase_for_frame(10, [rep], 10) == ("Descent", 1)
    assert _phase_for_frame(20, [rep], 10) == ("Bottom", 1)
    assert _phase_for_frame(30, [rep], 10) == ("Ascent", 1)
