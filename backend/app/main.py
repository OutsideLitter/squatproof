import shutil
import tempfile
from pathlib import Path
import re

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .jobs import jobs
from .settings import (
    ALLOWED_EXTENSIONS,
    DATA_DIR,
    FRONTEND_DIST,
    MAX_UPLOAD_BYTES,
)
from .storage import (
    VideoValidationError,
    analysis_directory,
    cleanup_expired,
    create_video,
    get_video_metadata,
    video_directory,
)


app = FastAPI(title="SquatProof", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BoundingBox(BaseModel):
    x: float = Field(ge=0)
    y: float = Field(ge=0)
    width: float = Field(gt=0)
    height: float = Field(gt=0)


class AnalysisRequest(BaseModel):
    video_id: str = Field(pattern=r"^[a-f0-9]{32}$")
    barbell_box: BoundingBox


def require_identifier(value: str) -> str:
    if not re.fullmatch(r"[a-f0-9]{32}", value):
        raise HTTPException(400, "无效资源标识。")
    return value


@app.on_event("startup")
def startup() -> None:
    cleanup_expired()


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "version": app.version}


@app.post("/api/videos")
async def upload_video(file: UploadFile = File(...)) -> dict:
    cleanup_expired()
    original_name = file.filename or "video"
    extension = Path(original_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "仅支持 MP4、MOV 和 WebM 视频。")

    temporary_directory = Path(tempfile.mkdtemp(prefix="squatproof-upload-"))
    temporary_path = temporary_directory / ("input" + extension)
    size = 0
    try:
        with temporary_path.open("wb") as output:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise HTTPException(413, "视频不能超过 200 MB。")
                output.write(chunk)
        try:
            metadata = create_video(temporary_path, original_name)
        except VideoValidationError as error:
            raise HTTPException(400, str(error)) from error
        return {
            **metadata,
            "preview_url": "/api/videos/%s/preview" % metadata["id"],
        }
    finally:
        await file.close()
        shutil.rmtree(temporary_directory, ignore_errors=True)


@app.get("/api/videos/{video_id}/preview")
def video_preview(video_id: str) -> FileResponse:
    require_identifier(video_id)
    path = video_directory(video_id) / "preview.jpg"
    if not path.exists():
        raise HTTPException(404, "视频不存在或已过期。")
    return FileResponse(path, media_type="image/jpeg")


@app.post("/api/analyses")
def create_analysis(request: AnalysisRequest) -> dict:
    require_identifier(request.video_id)
    try:
        metadata = get_video_metadata(request.video_id)
    except FileNotFoundError as error:
        raise HTTPException(404, "视频不存在或已过期。") from error
    box = request.barbell_box
    if box.x + box.width > metadata["width"] or box.y + box.height > metadata["height"]:
        raise HTTPException(400, "杠铃片框选区域超出视频画面。")
    analysis_id = jobs.create(
        request.video_id,
        (box.x, box.y, box.width, box.height),
    )
    return {"id": analysis_id, "status": "queued"}


@app.get("/api/analyses/{analysis_id}")
def analysis_status(analysis_id: str) -> dict:
    require_identifier(analysis_id)
    state = jobs.get(analysis_id)
    if state is None:
        raise HTTPException(404, "分析任务不存在或服务已重启。")
    if state["status"] == "completed":
        state["artifacts"] = {
            "video_url": "/api/analyses/%s/artifacts/video" % analysis_id,
            "evidence_base_url": "/api/analyses/%s/artifacts/evidence/" % analysis_id,
        }
    return state


@app.get("/api/analyses/{analysis_id}/artifacts/video")
def annotated_video(analysis_id: str) -> FileResponse:
    require_identifier(analysis_id)
    path = analysis_directory(analysis_id) / "annotated.mp4"
    if not path.exists():
        raise HTTPException(404, "标注视频尚未生成或已过期。")
    return FileResponse(path, media_type="video/mp4", filename="squatproof-analysis.mp4")


@app.get("/api/analyses/{analysis_id}/artifacts/evidence/{filename}")
def evidence_image(analysis_id: str, filename: str) -> FileResponse:
    require_identifier(analysis_id)
    safe_name = Path(filename).name
    if safe_name != filename:
        raise HTTPException(400, "无效文件名。")
    path = analysis_directory(analysis_id) / "evidence" / safe_name
    if not path.exists():
        raise HTTPException(404, "证据画面不存在或已过期。")
    return FileResponse(path, media_type="image/jpeg")


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{path:path}")
    def frontend(path: str) -> FileResponse:
        requested = FRONTEND_DIST / path
        if path and requested.is_file():
            return FileResponse(requested)
        return FileResponse(FRONTEND_DIST / "index.html")
