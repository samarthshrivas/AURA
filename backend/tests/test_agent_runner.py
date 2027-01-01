"""Tests for the LangGraph AgentRunner."""

from app.agents.nodes import AgentDependencies
from app.agents.runner import AgentRunner, LangGraphAgentRunner
from app.agents.state import ResearchState
from app.domain.enums import RunStatus
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider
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


def test_graph_generates_bounded_plan_and_completes() -> None:
    result = LangGraphAgentRunner(_deps()).run(_state())

    assert result["status"] == RunStatus.COMPLETED
    assert result["plan"] is not None
    assert len(result["plan"].steps) == 3
    assert result["step_count"] == 5


def test_graph_rejects_invalid_objective() -> None:
    result = LangGraphAgentRunner(_deps()).run(_state("ab"))

    assert result["status"] == RunStatus.FAILED
    assert result["error_code"] == "invalid_objective"
    assert result.get("plan") is None
