import os
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = APP_ROOT.parent.parent
DATA_DIR = Path(os.environ.get("SQUATPROOF_DATA_DIR", PROJECT_ROOT / "data")).resolve()
_PACKAGED_FRONTEND = APP_ROOT / "static"
_DEVELOPMENT_FRONTEND = PROJECT_ROOT / "frontend" / "dist"
FRONTEND_DIST = Path(
    os.environ.get(
        "SQUATPROOF_FRONTEND_DIST",
        _PACKAGED_FRONTEND if (_PACKAGED_FRONTEND / "index.html").exists() else _DEVELOPMENT_FRONTEND,
    )
).resolve()
MAX_UPLOAD_BYTES = 200 * 1024 * 1024
MIN_DURATION_SECONDS = 10.0
MAX_DURATION_SECONDS = 90.0
RETENTION_SECONDS = 24 * 60 * 60
ALLOWED_EXTENSIONS = {".mp4", ".mov", ".webm"}
