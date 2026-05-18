"""Cross-platform MIME detection. Uses libmagic when available, else signature sniffing."""

from __future__ import annotations

import mimetypes
from pathlib import Path

_magic = None
_magic_available: bool | None = None

# File signature → MIME (order matters for prefixes)
_SIGNATURES: list[tuple[bytes, str]] = [
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"GIF87a", "image/gif"),
    (b"GIF89a", "image/gif"),
    (b"RIFF", "audio/wav"),  # refined below for WEBP
    (b"%PDF", "application/pdf"),
    (b"ID3", "audio/mpeg"),
    (b"fLaC", "audio/flac"),
    (b"\x00\x00\x00", "video/mp4"),  # ftyp often at offset 4
]
_EXT_MIME = {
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


def _get_magic():
    global _magic, _magic_available
    if _magic_available is False:
        return None
    if _magic is not None:
        return _magic
    try:
        import magic as libmagic

        libmagic.from_buffer(b"", mime=True)
        _magic = libmagic
        _magic_available = True
        return _magic
    except Exception:
        _magic_available = False
        return None


def _sniff_buffer(data: bytes) -> str | None:
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if len(data) >= 12 and data[4:8] == b"ftyp":
        return "video/mp4"
    if len(data) >= 4 and data[:4] == b"RIFF" and len(data) >= 12 and data[8:12] == b"WAVE":
        return "audio/wav"
    if data[:2] == b"\xff\xfb" or data[:2] == b"\xff\xf3" or data[:2] == b"\xff\xf2":
        return "audio/mpeg"
    if data[:4] == b"PK\x03\x04":
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    for sig, mime in _SIGNATURES:
        if data.startswith(sig):
            if sig == b"RIFF":
                continue
            if sig == b"\x00\x00\x00" and len(data) >= 8 and data[4:8] == b"ftyp":
                return "video/mp4"
            if sig != b"\x00\x00\x00":
                return mime
    return None


def _sniff_path(path: str | Path) -> str | None:
    path = Path(path)
    try:
        with open(path, "rb") as f:
            header = f.read(4096)
        mime = _sniff_buffer(header)
        if mime:
            return mime
    except OSError:
        pass
    ext = path.suffix.lower()
    if ext in _EXT_MIME:
        m = _EXT_MIME[ext]
        return m if m != "image/image/jpeg" else "image/jpeg"
    return mimetypes.guess_type(str(path))[0]


def from_buffer(data: bytes, filename: str | None = None) -> str:
    lib = _get_magic()
    if lib:
        try:
            return lib.from_buffer(data, mime=True)
        except Exception:
            pass
    mime = _sniff_buffer(data)
    if mime:
        return mime
    if filename:
        ext = Path(filename).suffix.lower()
        if ext in _EXT_MIME:
            m = _EXT_MIME[ext]
            return m if m != "image/image/jpeg" else "image/jpeg"
        guessed = mimetypes.guess_type(filename)[0]
        if guessed:
            return guessed
    return "application/octet-stream"


def from_file(path: str | Path) -> str:
    path = Path(path)
    lib = _get_magic()
    if lib:
        try:
            return lib.from_file(str(path), mime=True)
        except Exception:
            pass
    mime = _sniff_path(path)
    return mime or "application/octet-stream"
