import json
import os
from datetime import datetime
from typing import Any, Optional

import asyncpg

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://forenseek:forenseek@localhost:5432/forenseek",
)

_pool: Optional[asyncpg.Pool] = None

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS jobs (
    id UUID PRIMARY KEY,
    filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_type TEXT NOT NULL,
    mime_type TEXT,
    status TEXT NOT NULL DEFAULT 'queued',
    progress_percent INT NOT NULL DEFAULT 0,
    progress_stage TEXT,
    report_json JSONB,
    file_hash_sha256 TEXT,
    blockchain_tx_hash TEXT,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs(created_at DESC);
"""


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(DATABASE_URL, min_size=2, max_size=10)
        async with _pool.acquire() as conn:
            await conn.execute(SCHEMA_SQL)
    return _pool


async def close_pool() -> None:
    global _pool
    if _pool:
        await _pool.close()
        _pool = None


async def create_job(
    job_id: str,
    filename: str,
    file_path: str,
    file_type: str,
    mime_type: Optional[str],
) -> dict[str, Any]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO jobs (id, filename, file_path, file_type, mime_type, status)
            VALUES ($1::uuid, $2, $3, $4, $5, 'queued')
            RETURNING id::text, filename, file_type, status, created_at
            """,
            job_id,
            filename,
            file_path,
            file_type,
            mime_type,
        )
    return dict(row)


async def update_job_progress(
    job_id: str, percent: int, stage: str, status: str = "processing"
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE jobs
            SET progress_percent = $2, progress_stage = $3, status = $4, updated_at = NOW()
            WHERE id = $1::uuid
            """,
            job_id,
            percent,
            stage,
            status,
        )


async def complete_job(
    job_id: str,
    report: dict[str, Any],
    file_hash: str,
    overall_risk: float,
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE jobs
            SET status = 'completed',
                report_json = $2::jsonb,
                file_hash_sha256 = $3,
                progress_percent = 100,
                progress_stage = 'finalized',
                completed_at = NOW(),
                updated_at = NOW()
            WHERE id = $1::uuid
            """,
            job_id,
            json.dumps(report, default=str),
            file_hash,
        )


async def fail_job(job_id: str, error: str) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE jobs
            SET status = 'failed', error_message = $2, updated_at = NOW()
            WHERE id = $1::uuid
            """,
            job_id,
            error,
        )


async def get_job(job_id: str) -> Optional[dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT id::text, filename, file_path, file_type, mime_type, status,
                   progress_percent, progress_stage, report_json, file_hash_sha256,
                   blockchain_tx_hash, error_message, created_at, completed_at
            FROM jobs WHERE id = $1::uuid
            """,
            job_id,
        )
    if not row:
        return None
    data = dict(row)
    if data.get("report_json") and isinstance(data["report_json"], str):
        data["report_json"] = json.loads(data["report_json"])
    return data


async def set_blockchain_tx(job_id: str, tx_hash: str) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE jobs SET blockchain_tx_hash = $2, updated_at = NOW()
            WHERE id = $1::uuid
            """,
            job_id,
            tx_hash,
        )
