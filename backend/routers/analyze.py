from fastapi import APIRouter, HTTPException

from db import database as db

router = APIRouter(prefix="/api/analyze", tags=["analyze"])


@router.get("/{job_id}")
async def get_analysis_status(job_id: str):
    job = await db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "job_id": job["id"],
        "status": job["status"],
        "progress_percent": job["progress_percent"],
        "progress_stage": job["progress_stage"],
        "error_message": job.get("error_message"),
    }
