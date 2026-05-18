import asyncio
from typing import Any

from models.schema import ProgressUpdate

_connections: dict[str, list[asyncio.Queue]] = {}


def subscribe(job_id: str) -> asyncio.Queue:
    queue: asyncio.Queue = asyncio.Queue()
    _connections.setdefault(job_id, []).append(queue)
    return queue


def unsubscribe(job_id: str, queue: asyncio.Queue) -> None:
    if job_id in _connections:
        _connections[job_id] = [q for q in _connections[job_id] if q is not queue]
        if not _connections[job_id]:
            del _connections[job_id]


async def emit_progress(job_id: str, stage: str, percent: int, message: str) -> None:
    update = ProgressUpdate(
        job_id=job_id, stage=stage, percent=percent, message=message
    )
    payload = update.model_dump()
    for queue in _connections.get(job_id, []):
        await queue.put(payload)


async def broadcast(job_id: str, data: dict[str, Any]) -> None:
    for queue in _connections.get(job_id, []):
        await queue.put(data)
