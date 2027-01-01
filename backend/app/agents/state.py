"""Typed state for the bounded research graph and its JSON serialization."""

import json
from typing import Any, TypedDict, cast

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


def serialize_state(state: ResearchState) -> str:
    """Serialize typed state to JSON for durable checkpoints."""
    data: dict[str, Any] = dict(state)
    if isinstance(data.get("constraints"), RunConstraints):
        data["constraints"] = data["constraints"].model_dump()
    if isinstance(data.get("status"), RunStatus):
        data["status"] = data["status"].value
    if isinstance(data.get("plan"), ResearchPlan):
        data["plan"] = data["plan"].model_dump(mode="json")
    if isinstance(data.get("report"), ResearchReport):
        data["report"] = data["report"].model_dump(mode="json")
    if isinstance(data.get("sources"), list):
        data["sources"] = [
            item.model_dump(mode="json") if isinstance(item, SourceRecord) else item
            for item in data["sources"]
        ]
    if isinstance(data.get("evidence"), list):
        data["evidence"] = [
            item.model_dump(mode="json") if isinstance(item, EvidenceRecord) else item
            for item in data["evidence"]
        ]
    return json.dumps(data)


def deserialize_state(raw: str) -> ResearchState:
    """Reconstruct typed state from a persisted checkpoint."""
    data: dict[str, Any] = json.loads(raw)
    if data.get("constraints") is not None:
        data["constraints"] = RunConstraints.model_validate(data["constraints"])
    if data.get("status") is not None:
        data["status"] = RunStatus(data["status"])
    if data.get("plan") is not None:
        data["plan"] = ResearchPlan.model_validate(data["plan"])
    if data.get("report") is not None:
        data["report"] = ResearchReport.model_validate(data["report"])
    if data.get("sources") is not None:
        data["sources"] = [SourceRecord.model_validate(item) for item in data["sources"]]
    if data.get("evidence") is not None:
        data["evidence"] = [EvidenceRecord.model_validate(item) for item in data["evidence"]]
    return cast(ResearchState, data)
