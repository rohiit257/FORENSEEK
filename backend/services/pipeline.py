from datetime import datetime, timezone

from db import database as db
from models.schema import FileType, ForensicReport, JobStatus
from services import (
    audio_analyzer,
    deepfake_detector,
    document_analyzer,
    groq_reporter,
    image_analyzer,
    integrity,
    metadata_extractor,
    progress,
    steganography,
    video_analyzer,
)
from services.integrity import check_integrity


def _compute_risk(
    metadata_anomalies: int,
    deepfake,
    stego,
    integrity_result,
) -> float:
    score = 10.0
    score += min(metadata_anomalies * 12, 36)
    if deepfake and deepfake.applicable and deepfake.label == "fake":
        score += deepfake.confidence * 40
    if stego and stego.suspicious:
        score += 25
    if integrity_result.mime_mismatch:
        score += 15
    if integrity_result.extension_mismatch:
        score += 10
    return min(round(score, 1), 100.0)


async def run_analysis(job_id: str, file_path: str, file_type: FileType, mime_type: str | None, filename: str):
    try:
        await db.update_job_progress(job_id, 0, "starting", "processing")

        await progress.emit_progress(job_id, "metadata", 10, "Extracting metadata...")
        metadata = await metadata_extractor.extract_metadata(file_path, file_type)
        await db.update_job_progress(job_id, 10, "metadata")

        await progress.emit_progress(job_id, "deepfake", 25, "Running AI detection model...")
        deepfake = await deepfake_detector.detect_deepfake(file_path, file_type)
        await db.update_job_progress(job_id, 25, "deepfake")

        await progress.emit_progress(job_id, "steganography", 45, "Scanning for steganography...")
        stego = await steganography.scan_steganography(file_path, file_type)
        await db.update_job_progress(job_id, 45, "steganography")

        await progress.emit_progress(job_id, "integrity", 65, "Running integrity checks...")
        integrity_result = await check_integrity(file_path, file_type, mime_type)
        await db.update_job_progress(job_id, 65, "integrity")

        media_analysis = None
        if file_type == FileType.IMAGE:
            media_analysis = await image_analyzer.analyze_image(file_path)
        elif file_type == FileType.VIDEO:
            media_analysis = await video_analyzer.analyze_video(file_path)
        elif file_type == FileType.AUDIO:
            media_analysis = await audio_analyzer.analyze_audio(file_path)
        elif file_type == FileType.DOCUMENT:
            media_analysis = await document_analyzer.analyze_document(file_path)

        partial = {
            "metadata": metadata.model_dump(),
            "deepfake": deepfake.model_dump() if deepfake else None,
            "steganography": stego.model_dump(),
            "integrity": integrity_result.model_dump(),
            "media_analysis": media_analysis.model_dump() if media_analysis else None,
        }
        risk = _compute_risk(
            len(metadata.anomalies),
            deepfake,
            stego,
            integrity_result,
        )
        partial["overall_risk_score"] = risk

        await progress.emit_progress(job_id, "narrative", 80, "Generating AI narrative...")
        narrative = await groq_reporter.generate_narrative(partial)
        await db.update_job_progress(job_id, 80, "narrative")

        job_row = await db.get_job(job_id)
        created_at = job_row["created_at"] if job_row else datetime.now(timezone.utc)

        report = ForensicReport(
            job_id=job_id,
            filename=filename,
            file_type=file_type,
            status=JobStatus.COMPLETED,
            created_at=created_at,
            completed_at=datetime.now(timezone.utc),
            overall_risk_score=risk,
            metadata=metadata,
            deepfake=deepfake,
            steganography=stego,
            integrity=integrity_result,
            media_analysis=media_analysis,
            narrative=narrative,
            file_hash_sha256=integrity_result.file_hash_sha256,
        )

        report_dict = report.model_dump(mode="json")
        await db.complete_job(job_id, report_dict, integrity_result.file_hash_sha256, risk)

        await progress.emit_progress(job_id, "finalized", 100, "Report finalized.")
        await progress.broadcast(job_id, {"type": "complete", "report": report_dict})

    except Exception as e:
        await db.fail_job(job_id, str(e))
        await progress.emit_progress(job_id, "failed", 0, str(e))
        await progress.broadcast(job_id, {"type": "error", "message": str(e)})
