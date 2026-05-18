import asyncio
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, UploadFile

from services.mime_detect import from_buffer as detect_mime

from db import database as db
from models.schema import FileType, JobStatus, UploadResponse
from services.pipeline import run_analysis

router = APIRouter(prefix="/api/upload", tags=["upload"])

UPLOAD_ROOT = Path(os.getenv("UPLOAD_DIR", "/tmp/forenseek"))

MIME_TO_TYPE = {
    "image/jpeg": FileType.IMAGE,
    "image/png": FileType.IMAGE,
    "image/webp": FileType.IMAGE,
    "image/gif": FileType.IMAGE,
    "video/mp4": FileType.VIDEO,
    "video/quicktime": FileType.VIDEO,
    "video/x-msvideo": FileType.VIDEO,
    "video/avi": FileType.VIDEO,
    "audio/mpeg": FileType.AUDIO,
    "audio/mp3": FileType.AUDIO,
    "audio/wav": FileType.AUDIO,
    "audio/x-wav": FileType.AUDIO,
    "audio/flac": FileType.AUDIO,
    "application/pdf": FileType.DOCUMENT,
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": FileType.DOCUMENT,
}


def detect_file_type(mime: str) -> FileType:
    return MIME_TO_TYPE.get(mime.split(";")[0].strip(), FileType.UNKNOWN)


@router.post("", response_model=UploadResponse)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
):
    job_id = str(uuid.uuid4())
    job_dir = UPLOAD_ROOT / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    safe_name = Path(file.filename or "upload").name
    file_path = job_dir / safe_name

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    mime = detect_mime(content, safe_name) or file.content_type or "application/octet-stream"

    file_type = detect_file_type(mime)
    if file_type == FileType.UNKNOWN:
        ext = Path(safe_name).suffix.lower()
        ext_map = {
            ".jpg": FileType.IMAGE,
            ".jpeg": FileType.IMAGE,
            ".png": FileType.IMAGE,
            ".webp": FileType.IMAGE,
            ".gif": FileType.IMAGE,
            ".mp4": FileType.VIDEO,
            ".mov": FileType.VIDEO,
            ".avi": FileType.VIDEO,
            ".mp3": FileType.AUDIO,
            ".wav": FileType.AUDIO,
            ".flac": FileType.AUDIO,
            ".pdf": FileType.DOCUMENT,
            ".docx": FileType.DOCUMENT,
        }
        file_type = ext_map.get(ext, FileType.UNKNOWN)

    await db.create_job(job_id, safe_name, str(file_path), file_type.value, mime)

    background_tasks.add_task(
        run_analysis, job_id, str(file_path), file_type, mime, safe_name
    )

    return UploadResponse(
        job_id=job_id,
        file_type=file_type,
        filename=safe_name,
        status=JobStatus.QUEUED,
    )
