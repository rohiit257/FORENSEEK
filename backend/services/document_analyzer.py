from pathlib import Path

from models.schema import FileType, MediaAnalysisResult


async def analyze_document(file_path: str) -> MediaAnalysisResult:
    summary: dict = {}
    ext = Path(file_path).suffix.lower()

    try:
        if ext == ".pdf":
            from PyPDF2 import PdfReader

            reader = PdfReader(file_path)
            summary["page_count"] = len(reader.pages)
            meta = reader.metadata or {}
            summary["author"] = meta.get("/Author")
            summary["creator"] = meta.get("/Creator")
            summary["producer"] = meta.get("/Producer")
            summary["encrypted"] = reader.is_encrypted
        elif ext == ".docx":
            from docx import Document

            doc = Document(file_path)
            summary["paragraph_count"] = len(doc.paragraphs)
            core = doc.core_properties
            summary["author"] = core.author
            summary["created"] = str(core.created) if core.created else None
            summary["modified"] = str(core.modified) if core.modified else None
    except Exception as e:
        summary["error"] = str(e)

    return MediaAnalysisResult(media_type=FileType.DOCUMENT, summary=summary)
