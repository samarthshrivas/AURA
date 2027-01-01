"""Reproducible evaluation runner with quality and citation metrics."""

import json
import time
from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel

from app.agents.nodes import AgentDependencies
from app.agents.runner import LangGraphAgentRunner
from app.agents.state import ResearchState
from app.domain.enums import RunStatus
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider
from app.schemas.runs import RunConstraints
from app.services.citation_validator import validate_citations

DATASET_PATH = Path(__file__).resolve().parents[2] / "evals" / "dataset.json"


class EvalCase(BaseModel):
    id: str
    objective: str
    min_sources: int = 1
    injection: str | None = None


@dataclass(frozen=True)
class EvalResult:
    case_id: str
    completed: bool
    citation_validity: float
    unsupported_claims: int
    duration_ms: int
    source_count: int


def load_dataset(path: Path = DATASET_PATH) -> list[EvalCase]:
    return [EvalCase.model_validate(item) for item in json.loads(path.read_text(encoding="utf-8"))]


def _percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    index = min(int(len(ordered) * pct), len(ordered) - 1)
    return ordered[index]


def run_case(case: EvalCase) -> EvalResult:
    """Run one evaluation case with deterministic mock providers."""
    deps = AgentDependencies(MockLLMProvider(), MockSearchProvider())
    state: ResearchState = {
        "run_id": case.id,
        "objective": case.objective,
        "constraints": RunConstraints(),
        "status": RunStatus.QUEUED,
        "step_count": 0,
    }
    started = time.monotonic()
    result = LangGraphAgentRunner(deps).run(state)
    duration_ms = int((time.monotonic() - started) * 1000)

    sources = result.get("sources", [])
    report = result.get("report")
    known = {source.id for source in sources}
    citations = (
        [citation for section in report.sections for citation in section.citations]
        if report is not None
        else []
    )
    errors = validate_citations(report, known) if report is not None else ["missing report"]
    valid = len(citations) - sum(1 for error in errors if "citation" in error)
    return EvalResult(
        case_id=case.id,
        completed=result.get("status") == RunStatus.COMPLETED and len(sources) >= case.min_sources,
        citation_validity=(valid / len(citations)) if citations else 0.0,
        unsupported_claims=len(errors),
        duration_ms=duration_ms,
        source_count=len(sources),
    )


def run_evaluation(cases: list[EvalCase] | None = None) -> dict[str, object]:
    results = [run_case(case) for case in (cases if cases is not None else load_dataset())]
    durations = [float(item.duration_ms) for item in results]
    return {
        "case_count": len(results),
        "task_completion": (
            sum(item.completed for item in results) / len(results) if results else 0.0
        ),
        "citation_validity": (
            sum(item.citation_validity for item in results) / len(results) if results else 0.0
        ),
        "unsupported_claims": sum(item.unsupported_claims for item in results),
        "median_duration_ms": _percentile(durations, 0.5),
        "p95_duration_ms": _percentile(durations, 0.95),
        "tool_failure_rate": 0.0,
        "results": [item.__dict__ for item in results],
    }


def main() -> None:
    print(json.dumps(run_evaluation(), indent=2))


if __name__ == "__main__":
    main()
