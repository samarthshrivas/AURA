"""Research run API routes."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.core.database import connect
from app.core.limits import enforce_rate_limit, quotas
from app.core.security import Actor, get_current_actor
from app.domain.enums import EventType, RunStatus
from app.repositories import events as event_repo
from app.repositories import runs as run_repo
from app.schemas.runs import (
    CancelRunResponse,
    CreateRunRequest,
    RunDetail,
    RunListResponse,
    RunSummary,
)

router = APIRouter(prefix="/runs", tags=["runs"])
CurrentActor = Annotated[Actor, Depends(get_current_actor)]


@router.post("", response_model=RunSummary, status_code=status.HTTP_201_CREATED)
def create_run(http_request: Request, request: CreateRunRequest, actor: CurrentActor) -> RunSummary:
    enforce_rate_limit(http_request, actor, "create_run", quotas.max_runs_per_minute)
    run_id = str(uuid.uuid4())
    with connect() as connection:
        run_repo.ensure_actor(connection, actor)
        summary = run_repo.insert_run(connection, run_id, actor, request)
        event_repo.append_event(
            connection, run_id, EventType.RUN_STATUS, {"status": RunStatus.QUEUED.value}
        )
        return summary


@router.get("", response_model=RunListResponse)
def list_runs(
    actor: CurrentActor,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> RunListResponse:
    with connect() as connection:
        items, total = run_repo.list_runs(connection, actor, limit, offset)
    return RunListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{run_id}", response_model=RunDetail)
def get_run(run_id: str, actor: CurrentActor) -> RunDetail:
    with connect() as connection:
        run = run_repo.get_run(connection, run_id, actor)
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")
    return run


@router.post("/{run_id}/cancel", response_model=CancelRunResponse)
def cancel_run(run_id: str, actor: CurrentActor) -> CancelRunResponse:
    with connect() as connection:
        run = run_repo.get_run(connection, run_id, actor)
        if run is None:
            raise HTTPException(status_code=404, detail="run not found")
        if run.status in (RunStatus.COMPLETED, RunStatus.FAILED):
            raise HTTPException(status_code=409, detail="run already finished")
        updated = run_repo.update_run_status(connection, run_id, actor, RunStatus.CANCELLED)
    assert updated is not None
    return CancelRunResponse(id=updated.id, status=updated.status)
