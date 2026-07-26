from typing import Optional, Tuple

import cv2


class BarTracker:
    def __init__(self, first_frame, bounding_box: Tuple[float, float, float, float]) -> None:
        x, y, width, height = bounding_box
        frame_height, frame_width = first_frame.shape[:2]
        if width < 8 or height < 8:
            raise ValueError("杠铃片框选区域过小。")
        if x < 0 or y < 0 or x + width > frame_width or y + height > frame_height:
            raise ValueError("杠铃片框选区域超出视频画面。")

        # OpenCV 4.11's Python binding rejects float coordinates even though
        # older CSRT bindings accepted them. The browser naturally produces
        # sub-pixel values, so normalize the ROI to a valid integer rectangle.
        left = max(0, min(frame_width - 1, int(round(x))))
        top = max(0, min(frame_height - 1, int(round(y))))
        right = max(left + 1, min(frame_width, int(round(x + width))))
        bottom = max(top + 1, min(frame_height, int(round(y + height))))
        integer_box = (left, top, right - left, bottom - top)
        if integer_box[2] < 8 or integer_box[3] < 8:
            raise ValueError("杠铃片框选区域取整后过小。")

        factory = getattr(cv2, "TrackerCSRT_create", None)
        if factory is None and hasattr(cv2, "legacy"):
            factory = getattr(cv2.legacy, "TrackerCSRT_create", None)
        if factory is None:
            raise RuntimeError("当前 OpenCV 未包含 CSRT 跟踪器。")
        self._tracker = factory()
        initialized = self._tracker.init(first_frame, integer_box)
        if initialized is False:
            raise ValueError("无法从框选区域初始化杠铃跟踪。")
        self._width = frame_width
        self.current_box: Optional[Tuple[float, float, float, float]] = integer_box

    def first(self) -> Tuple[float, bool]:
        assert self.current_box is not None
        x, _, width, _ = self.current_box
        return (x + width / 2) / self._width, True

    def update(self, frame) -> Tuple[Optional[float], bool]:
        ok, box = self._tracker.update(frame)
        if not ok:
            self.current_box = None
            return None, False
        x, y, width, height = [float(value) for value in box]
        self.current_box = (x, y, width, height)
        return (x + width / 2) / self._width, True
