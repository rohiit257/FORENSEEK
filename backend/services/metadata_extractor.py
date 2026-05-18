import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from PIL import Image

from models.schema import AnomalyFlag, FileType, MetadataResult


def _run_exiftool(file_path: str) -> dict[str, Any]:
    try:
        result = subprocess.run(
            ["exiftool", "-json", "-G", file_path],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode == 0 and result.stdout.strip():
            data = json.loads(result.stdout)
            return data[0] if isinstance(data, list) and data else {}
    except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError):
        pass
    return {}


def _parse_date(value: Any) -> Optional[datetime]:
    if not value:
        return None
    for fmt in (
        "%Y:%m:%d %H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y:%m:%d %H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
    ):
        try:
            s = str(value).replace("Z", "+00:00")
            if "+" not in s and "-" not in s[10:]:
                return datetime.strptime(s[:19], fmt[:19].replace("%z", ""))
            return datetime.fromisoformat(s.replace(" ", "T", 1) if "T" not in s else s)
        except ValueError:
            continue
    return None


def _check_anomalies(meta: dict[str, Any], file_type: FileType) -> list[AnomalyFlag]:
    flags: list[AnomalyFlag] = []
    now = datetime.now(timezone.utc)

    if len(meta) < 3:
        flags.append(
            AnomalyFlag(
                code="METADATA_STRIPPED",
                severity="medium",
                description="Very little metadata present; file may have been sanitized.",
            )
        )

    for key in ("DateTimeOriginal", "CreateDate", "CreationDate", "ModifyDate"):
        dt = _parse_date(meta.get(key) or meta.get(f"EXIF:{key}"))
        if dt and dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        if dt and dt > now:
            flags.append(
                AnomalyFlag(
                    code="FUTURE_TIMESTAMP",
                    severity="high",
                    description=f"{key} is in the future ({dt.isoformat()}).",
                )
            )

    software = str(meta.get("Software") or meta.get("ProcessingSoftware") or "")
    make = str(meta.get("Make") or meta.get("CameraMake") or "")
    model = str(meta.get("Model") or meta.get("CameraModelName") or "")
    if software and make and model and make.lower() not in software.lower():
        if "photoshop" in software.lower() or "gimp" in software.lower():
            flags.append(
                AnomalyFlag(
                    code="EDITING_SOFTWARE",
                    severity="low",
                    description=f"Editing software detected: {software}",
                )
            )

    if file_type == FileType.DOCUMENT:
        if meta.get("HasJavaScript") in (True, "Yes", "true"):
            flags.append(
                AnomalyFlag(
                    code="PDF_JAVASCRIPT",
                    severity="high",
                    description="PDF contains JavaScript actions.",
                )
            )

    return flags


def _normalize_exif(raw: dict[str, Any]) -> dict[str, Any]:
    normalized: dict[str, Any] = {}
    for k, v in raw.items():
        key = k.split(":", 1)[-1] if ":" in k else k
        normalized[key] = v
    return normalized


def _pillow_image_meta(path: str) -> dict[str, Any]:
    try:
        with Image.open(path) as img:
            return {
                "resolution": f"{img.width}x{img.height}",
                "mode": img.mode,
                "format": img.format,
                "bit_depth": getattr(img, "bits", None),
            }
    except Exception:
        return {}


async def extract_metadata(file_path: str, file_type: FileType) -> MetadataResult:
    raw_exif = _run_exiftool(file_path)
    meta = _normalize_exif(raw_exif)
    path = Path(file_path)

    meta["filename"] = path.name
    meta["file_size"] = path.stat().st_size

    if file_type == FileType.IMAGE:
        meta.update(_pillow_image_meta(file_path))
        meta.setdefault("camera_make", meta.get("Make"))
        meta.setdefault("camera_model", meta.get("Model"))
        meta.setdefault("gps_coordinates", meta.get("GPSPosition"))
        meta.setdefault("color_profile", meta.get("ICCProfileName"))
        meta.setdefault("creation_date", meta.get("DateTimeOriginal") or meta.get("CreateDate"))
        meta.setdefault("modification_date", meta.get("ModifyDate"))

    elif file_type == FileType.VIDEO:
        meta.setdefault("codec", meta.get("VideoCodec") or meta.get("CompressorID"))
        meta.setdefault("duration", meta.get("Duration"))
        meta.setdefault("fps", meta.get("VideoFrameRate") or meta.get("FrameRate"))
        meta.setdefault("resolution", meta.get("ImageSize") or meta.get("SourceImageWidth"))
        meta.setdefault("encoder", meta.get("Encoder") or meta.get("CompressorName"))
        meta.setdefault("audio_tracks", meta.get("AudioFormat"))

    elif file_type == FileType.AUDIO:
        meta.setdefault("codec", meta.get("AudioFormat") or meta.get("CodecID"))
        meta.setdefault("sample_rate", meta.get("SampleRate"))
        meta.setdefault("bitrate", meta.get("Bitrate") or meta.get("AudioBitrate"))
        meta.setdefault("duration", meta.get("Duration"))

    elif file_type == FileType.DOCUMENT:
        meta.setdefault("author", meta.get("Author"))
        meta.setdefault("creator", meta.get("Creator"))
        meta.setdefault("producer", meta.get("Producer"))
        meta.setdefault("page_count", meta.get("PageCount"))
        meta.setdefault("has_javascript", meta.get("HasJavaScript"))

    anomalies = _check_anomalies(meta, file_type)
    return MetadataResult(raw=meta, anomalies=anomalies)
