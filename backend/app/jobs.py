import threading
import traceback
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .analysis.pipeline import run_analysis
from .settings import APP_ROOT
from .storage import analysis_directory, video_directory, write_json


class JobManager:
    def __init__(self) -> None:
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="squat-analysis")
        self._lock = threading.Lock()
        self._states: Dict[str, Dict[str, Any]] = {}

    def create(self, video_id: str, bbox: Tuple[float, float, float, float]) -> str:
        analysis_id = uuid.uuid4().hex
        state = {
            "id": analysis_id,
            "video_id": video_id,
            "status": "queued",
            "progress": 0,
            "message": "等待分析",
            "error": None,
            "report": None,
        }
        directory = analysis_directory(analysis_id)
        directory.mkdir(parents=True, exist_ok=False)
        with self._lock:
            self._states[analysis_id] = state
        write_json(directory / "state.json", state)
        self._executor.submit(self._run, analysis_id, video_id, bbox)
        return analysis_id

    def _set(self, analysis_id: str, **changes: Any) -> None:
        with self._lock:
            state = self._states[analysis_id]
            state.update(changes)
            snapshot = dict(state)
        write_json(analysis_directory(analysis_id) / "state.json", snapshot)

    def _run(
        self,
        analysis_id: str,
        video_id: str,
        bbox: Tuple[float, float, float, float],
    ) -> None:
        try:
            self._set(analysis_id, status="processing", progress=1, message="正在准备视频")

            def progress(percent: int, message: str) -> None:
                self._set(analysis_id, progress=percent, message=message)

            report = run_analysis(
                video_directory(video_id) / "video.mp4",
                analysis_directory(analysis_id),
                bbox,
                APP_ROOT / "config" / "analysis.v1.yaml",
                progress,
            )
            self._set(
                analysis_id,
                status="completed",
                progress=100,
                message="分析完成",
                report=report,
            )
        except Exception as error:
            traceback.print_exc()
            self._set(
                analysis_id,
                status="failed",
                message="分析失败",
                error=str(error) or error.__class__.__name__,
            )

    def get(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            state = self._states.get(analysis_id)
            return dict(state) if state else None


jobs = JobManager()

