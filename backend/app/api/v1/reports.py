"""Report and sources API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.database import connect
from app.core.security import Actor, get_current_actor
from app.repositories import artifacts as artifact_repo
from app.repositories import evidence as evidence_repo
from app.repositories import runs as run_repo
from app.repositories import sources as source_repo
from app.schemas.report import ResearchReport
from app.schemas.reports import SourcesResponse

router = APIRouter(prefix="/runs", tags=["reports"])
CurrentActor = Annotated[Actor, Depends(get_current_actor)]


@router.get("/{run_id}/report", response_model=ResearchReport)
def get_report(run_id: str, actor: CurrentActor) -> ResearchReport:
    with connect() as connection:
        if run_repo.get_run(connection, run_id, actor) is None:
            raise HTTPException(status_code=404, detail="run not found")
        report = artifact_repo.get_report_artifact(connection, run_id, actor)
    if report is None:
        raise HTTPException(status_code=404, detail="report not available")
    return report


@router.get("/{run_id}/sources", response_model=SourcesResponse)
def get_sources(run_id: str, actor: CurrentActor) -> SourcesResponse:
    with connect() as connection:
        if run_repo.get_run(connection, run_id, actor) is None:
            raise HTTPException(status_code=404, detail="run not found")
        sources = source_repo.list_sources(connection, run_id, actor)
        evidence = evidence_repo.list_evidence_for_run(connection, run_id, actor)
    return SourcesResponse(sources=sources, evidence=evidence)
