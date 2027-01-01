"""Persisted SSE event stream with reconnect replay."""

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from app.core.database import connect
from app.core.security import Actor, get_current_actor
from app.domain.enums import RunStatus
from app.repositories import events as event_repo
from app.repositories import runs as run_repo
from app.schemas.events import RunEvent

router = APIRouter(prefix="/runs", tags=["events"])
CurrentActor = Annotated[Actor, Depends(get_current_actor)]
POLL_INTERVAL_SECONDS = 0.4
MAX_STREAM_SECONDS = 300
TERMINAL_STATUSES = frozenset({RunStatus.COMPLETED, RunStatus.CANCELLED, RunStatus.FAILED})


def format_sse(event: RunEvent) -> str:
    """Serialize a persisted event as an SSE frame with its replay ID."""
    data = json.dumps(
        {
            "sequence": event.sequence,
            "event_type": event.event_type.value,
            "payload": event.payload,
            "created_at": event.created_at.isoformat(),
        }
    )
    return f"id: {event.sequence}\nevent: {event.event_type.value}\ndata: {data}\n\n"


@router.get("/{run_id}/events")
async def stream_events(
    run_id: str,
    request: Request,
    actor: CurrentActor,
    after: int = Query(default=0, ge=0),
) -> StreamingResponse:
    """Stream persisted events, replaying those missed since Last-Event-ID."""
    with connect() as connection:
        run = run_repo.get_run(connection, run_id, actor)
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")

    header = request.headers.get("last-event-id")
    start_after = int(header) if header and header.isdigit() else after

    async def event_generator() -> AsyncIterator[str]:
        cursor = start_after
        elapsed = 0.0
        while elapsed < MAX_STREAM_SECONDS:
            if await request.is_disconnected():
                return
            with connect() as connection:
                batch = event_repo.list_events(connection, run_id, after_sequence=cursor)
                current = run_repo.get_run(connection, run_id, actor)
            for event in batch:
                cursor = event.sequence
                yield format_sse(event)
            if current is not None and current.status in TERMINAL_STATUSES and not batch:
                return
            await asyncio.sleep(POLL_INTERVAL_SECONDS)
            elapsed += POLL_INTERVAL_SECONDS

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
