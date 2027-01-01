"""Tests for the four graph node contracts."""

from app.agents.nodes import (
    AgentDependencies,
    planner_node,
    researcher_node,
    synthesizer_node,
    verifier_node,
)
from app.agents.runner import AgentRunner, LangGraphAgentRunner
from app.agents.state import ResearchState
from app.domain.enums import RunStatus
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider
from app.schemas.report import Citation, ReportSection, ResearchReport
from app.schemas.runs import RunConstraints


def _state(objective: str = "Compare open-source LLMs") -> ResearchState:
    return {
        "run_id": "run-1",
        "objective": objective,
        "constraints": RunConstraints(),
        "status": RunStatus.QUEUED,
        "step_count": 0,
    }


def _deps() -> AgentDependencies:
    return AgentDependencies(MockLLMProvider(), MockSearchProvider())


def test_runner_conforms_to_interface() -> None:
    assert isinstance(LangGraphAgentRunner(_deps()), AgentRunner)


def test_full_graph_produces_verified_citation_backed_report() -> None:
    result = LangGraphAgentRunner(_deps()).run(_state())

    assert result["status"] == RunStatus.COMPLETED
    assert result["plan"] is not None
    assert len(result["sources"]) > 0
    assert result["report"] is not None
    assert result["report"].source_ids
    assert result["step_count"] == 5


def test_graph_rejects_invalid_objective() -> None:
    result = LangGraphAgentRunner(_deps()).run(_state("ab"))
    assert result["status"] == RunStatus.FAILED
    assert result["error_code"] == "invalid_objective"


def test_verifier_rejects_unknown_citation() -> None:
    state = _state()
    state["sources"] = []
    state["report"] = ResearchReport(
        objective="Valid objective",
        summary="s",
        sections=[
            ReportSection(
                title="Bad",
                body="b",
                citations=[Citation(source_id="unknown", claim="c", snippet="s")],
            )
        ],
        source_ids=["unknown"],
    )
    result = verifier_node(state, _deps())
    assert result["status"] == RunStatus.FAILED
    assert result["error_code"] == "citation_integrity"


def test_individual_node_contracts() -> None:
    deps = _deps()
    state = planner_node(_state(), deps)
    assert state["plan"] is not None
    state = researcher_node(state, deps)
    assert state["sources"] and state["evidence"]
    state = synthesizer_node(state, deps)
    assert state["report"] is not None
    state = verifier_node(state, deps)
    assert state["status"] == RunStatus.COMPLETED
