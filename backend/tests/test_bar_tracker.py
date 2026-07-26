import numpy as np

from squatproof.analysis.bar_tracker import BarTracker


def test_csrt_accepts_browser_float_bounding_box():
    frame = np.zeros((240, 320, 3), dtype=np.uint8)
    frame[80:141, 120:181] = 255

    tracker = BarTracker(frame, (119.6, 79.7, 61.2, 60.8))

    center, tracking = tracker.first()
    assert tracking is True
    assert center == 150.5 / 320
    assert tracker.current_box == (120, 80, 61, 60)
