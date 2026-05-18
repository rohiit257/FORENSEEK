import io
import json
from datetime import datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from db import database as db

router = APIRouter(prefix="/api/report", tags=["report"])


@router.get("/{job_id}")
async def get_report(job_id: str):
    job = await db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job["status"] != "completed" or not job.get("report_json"):
        raise HTTPException(status_code=202, detail="Report not ready")

    report = job["report_json"]
    if isinstance(report, str):
        report = json.loads(report)

    return {
        "job_id": job_id,
        "status": job["status"],
        "blockchain_tx_hash": job.get("blockchain_tx_hash"),
        "report": report,
    }


@router.get("/{job_id}/pdf")
async def export_pdf(job_id: str):
    job = await db.get_job(job_id)
    if not job or not job.get("report_json"):
        raise HTTPException(status_code=404, detail="Report not found")

    report = job["report_json"]
    if isinstance(report, str):
        report = json.loads(report)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("<b>FORENSEEK Forensic Report</b>", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Job ID: {job_id}", styles["Normal"]))
    story.append(Paragraph(f"File: {report.get('filename', 'N/A')}", styles["Normal"]))
    story.append(
        Paragraph(
            f"Risk Score: {report.get('overall_risk_score', 0)}/100",
            styles["Normal"],
        )
    )
    story.append(Paragraph(f"SHA-256: {report.get('file_hash_sha256', '')}", styles["Normal"]))
    story.append(Spacer(1, 12))

    narrative = report.get("narrative") or {}
    story.append(Paragraph("<b>Executive Summary</b>", styles["Heading2"]))
    story.append(Paragraph(narrative.get("executive_summary", "N/A"), styles["Normal"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("<b>Technical Findings</b>", styles["Heading2"]))
    story.append(Paragraph(narrative.get("technical_findings", "N/A")[:3000], styles["Normal"]))

    doc.build(story)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="forenseek-{job_id}.pdf"'},
    )


@router.post("/{job_id}/anchor")
async def record_anchor(job_id: str, body: dict):
    tx_hash = body.get("tx_hash")
    if not tx_hash:
        raise HTTPException(status_code=400, detail="tx_hash required")
    job = await db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    await db.set_blockchain_tx(job_id, tx_hash)
    return {"job_id": job_id, "blockchain_tx_hash": tx_hash}
