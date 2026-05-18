from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FileType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    UNKNOWN = "unknown"


class UploadResponse(BaseModel):
    job_id: str
    file_type: FileType
    filename: str
    status: JobStatus


class ProgressUpdate(BaseModel):
    job_id: str
    stage: str
    percent: int
    message: str


class AnomalyFlag(BaseModel):
    code: str
    severity: str  # low | medium | high
    description: str


class MetadataResult(BaseModel):
    raw: dict[str, Any] = Field(default_factory=dict)
    anomalies: list[AnomalyFlag] = Field(default_factory=list)


class DeepfakeResult(BaseModel):
    label: str
    confidence: float
    model: str
    applicable: bool = True


class SteganographyResult(BaseModel):
    lsb_entropy: Optional[float] = None
    chi_square_p_value: Optional[float] = None
    suspicious: bool = False
    details: str = ""


class IntegrityResult(BaseModel):
    file_hash_sha256: str
    size_bytes: int
    mime_declared: Optional[str] = None
    mime_detected: Optional[str] = None
    mime_mismatch: bool = False
    extension_mismatch: bool = False
    notes: list[str] = Field(default_factory=list)


class MediaAnalysisResult(BaseModel):
    media_type: FileType
    summary: dict[str, Any] = Field(default_factory=dict)


class GroqNarrative(BaseModel):
    executive_summary: str
    technical_findings: str
    risk_assessment: str
    recommendations: list[str] = Field(default_factory=list)


class ForensicReport(BaseModel):
    job_id: str
    filename: str
    file_type: FileType
    status: JobStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    overall_risk_score: float = 0.0
    metadata: MetadataResult
    deepfake: Optional[DeepfakeResult] = None
    steganography: SteganographyResult
    integrity: IntegrityResult
    media_analysis: Optional[MediaAnalysisResult] = None
    narrative: Optional[GroqNarrative] = None
    blockchain_tx_hash: Optional[str] = None
    file_hash_sha256: str
