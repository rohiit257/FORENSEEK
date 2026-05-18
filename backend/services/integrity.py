import hashlib
import mimetypes
from pathlib import Path

from models.schema import FileType, IntegrityResult
from services.mime_detect import from_file as detect_mime_from_file


MIME_MAP = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".avi": "video/x-msvideo",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".flac": "audio/flac",
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


async def check_integrity(
    file_path: str, file_type: FileType, declared_mime: str | None
) -> IntegrityResult:
    path = Path(file_path)
    size = path.stat().st_size
    file_hash = _sha256(file_path)
    notes: list[str] = []

    detected = detect_mime_from_file(file_path)
    if not detected:
        detected = mimetypes.guess_type(file_path)[0]

    ext = path.suffix.lower()
    expected_mime = MIME_MAP.get(ext)
    mime_mismatch = bool(
        detected and expected_mime and detected.split(";")[0] != expected_mime
    )
    extension_mismatch = bool(
        detected and expected_mime and declared_mime and declared_mime != detected
    )

    if mime_mismatch:
        notes.append(
            f"Detected MIME ({detected}) differs from extension expectation ({expected_mime})."
        )
    if size == 0:
        notes.append("File is empty.")
    if size > 500 * 1024 * 1024:
        notes.append("Very large file; partial analysis may apply.")

    return IntegrityResult(
        file_hash_sha256=file_hash,
        size_bytes=size,
        mime_declared=declared_mime,
        mime_detected=detected,
        mime_mismatch=mime_mismatch,
        extension_mismatch=extension_mismatch,
        notes=notes,
    )
