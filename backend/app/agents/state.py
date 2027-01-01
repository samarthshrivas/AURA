"""Typed state for the bounded research graph."""

from typing import TypedDict

from app.domain.enums import RunStatus
from app.schemas.evidence import EvidenceRecord
from app.schemas.plan import ResearchPlan
from app.schemas.report import ResearchReport
from app.schemas.runs import RunConstraints
from app.schemas.sources import SourceRecord


class ResearchState(TypedDict, total=False):
    run_id: str
    objective: str
    constraints: RunConstraints
    status: RunStatus
    plan: ResearchPlan | None
    sources: list[SourceRecord]
    evidence: list[EvidenceRecord]
    report: ResearchReport | None
    step_count: int
    error_code: str | None
