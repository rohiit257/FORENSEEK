from pathlib import Path

from PIL import Image

from models.schema import FileType, MediaAnalysisResult


async def analyze_image(file_path: str) -> MediaAnalysisResult:
    summary: dict = {}
    try:
        with Image.open(file_path) as img:
            summary["dimensions"] = f"{img.width}x{img.height}"
            summary["format"] = img.format
            summary["mode"] = img.mode
            if hasattr(img, "is_animated"):
                summary["animated"] = bool(getattr(img, "is_animated", False))
            ext = Path(file_path).suffix.lower()
            fmt_map = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP", ".gif": "GIF"}
            expected = fmt_map.get(ext)
            summary["format_extension_match"] = expected is None or img.format == expected
    except Exception as e:
        summary["error"] = str(e)

    return MediaAnalysisResult(media_type=FileType.IMAGE, summary=summary)
