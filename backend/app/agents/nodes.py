"""Defined node contracts for the bounded research graph."""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from app.agents.state import ResearchState
from app.domain.enums import RunStatus
from app.providers.base import LLMProvider, SearchProvider
from app.schemas.evidence import EvidenceRecord
from app.schemas.report import ResearchReport
from app.schemas.sources import SourceRecord
from app.services.budgets import BudgetTracker
from app.services.citation_validator import CitationIntegrityError, validate_report_or_raise
from app.services.planning import generate_plan
from app.services.reporting import generate_report
from app.tools.search import compute_content_hash, normalize_url


@dataclass(frozen=True)
class AgentDependencies:
    llm: LLMProvider
    search: SearchProvider
    budget: BudgetTracker | None = None


def planner_node(state: ResearchState, deps: AgentDependencies) -> ResearchState:
    """Create a schema-valid plan bounded by the run's step budget."""
    constraints = state.get("constraints")
    if constraints is None:
        return {**state, "status": RunStatus.FAILED, "error_code": "missing_constraints"}
    plan = generate_plan(state["objective"], constraints, deps.llm)
    return {**state, "plan": plan, "step_count": state.get("step_count", 0) + 1}


def researcher_node(state: ResearchState, deps: AgentDependencies) -> ResearchState:
    """Collect normalized, deduplicated sources and evidence snippets."""
    constraints = state.get("constraints")
    max_results = constraints.max_sources if constraints else 5
    if deps.budget is not None:
        max_results = min(max_results, max(0, deps.budget.max_sources - deps.budget.sources_used))
    if max_results == 0:
        return {**state, "sources": [], "evidence": []}
    results = deps.search.search(state["objective"], max_results=max_results)
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    sources: list[SourceRecord] = []
    evidence: list[EvidenceRecord] = []
    seen: set[str] = set()
    for result in results:
        canonical = normalize_url(result.url)
        if canonical in seen:
            continue
        seen.add(canonical)
        source_id = str(uuid.uuid4())
        sources.append(
            SourceRecord(
                id=source_id,
                run_id=state["run_id"],
                url=result.url,
                canonical_url=canonical,
                title=result.title,
                domain=canonical.split("/")[2] if "/" in canonical else None,
                retrieved_at=datetime.fromisoformat(now.replace("Z", "+00:00")),
                published_at=result.published_at,
                content_hash=compute_content_hash(result),
                metadata={"snippet": result.snippet},
            )
        )
        evidence.append(
            EvidenceRecord(
                id=str(uuid.uuid4()),
                source_id=source_id,
                snippet=result.snippet,
                location_hint=canonical,
                claim_relation="supports",
            )
        )
    if deps.budget is not None:
        deps.budget.record_sources(len(sources))
    return {
        **state,
        "sources": sources,
        "evidence": evidence,
        "step_count": state.get("step_count", 0) + 1,
    }


def synthesizer_node(state: ResearchState, deps: AgentDependencies) -> ResearchState:
    """Draft a citation-backed report from collected sources and evidence."""
    report = generate_report(
        state["objective"],
        state.get("sources", []),
        state.get("evidence", []),
        deps.llm,
    )
    return {**state, "report": report, "step_count": state.get("step_count", 0) + 1}


def verifier_node(state: ResearchState, _deps: AgentDependencies) -> ResearchState:
    """Verify that every citation refers to a collected source."""
    report: ResearchReport | None = state.get("report")
    if report is None:
        return {**state, "status": RunStatus.FAILED, "error_code": "missing_report"}
    known = {source.id for source in state.get("sources", [])}
    try:
        validate_report_or_raise(report, known)
    except CitationIntegrityError:
        return {**state, "status": RunStatus.FAILED, "error_code": "citation_integrity"}
    return {**state, "status": RunStatus.COMPLETED, "step_count": state.get("step_count", 0) + 1}
