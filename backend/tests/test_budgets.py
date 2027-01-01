"""Tests for run budget enforcement and stop conditions."""

from app.agents.nodes import AgentDependencies
from app.agents.runner import LangGraphAgentRunner
from app.agents.state import ResearchState
from app.domain.enums import RunStatus
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider
from app.schemas.runs import RunConstraints
from app.services.budgets import BudgetTracker


def _state() -> ResearchState:
    return {
        "run_id": "run-1",
        "objective": "Compare open-source LLMs",
        "constraints": RunConstraints(),
        "status": RunStatus.QUEUED,
        "step_count": 0,
    }


def test_step_budget_stops_graph() -> None:
    budget = BudgetTracker(max_steps=2, max_sources=12, max_runtime_seconds=600)
    deps = AgentDependencies(MockLLMProvider(), MockSearchProvider(), budget)

    result = LangGraphAgentRunner(deps).run(_state())

    assert result["status"] == RunStatus.FAILED
    assert result["error_code"] == "step_budget_exceeded"
    assert budget.steps_used == 2


def test_time_budget_stops_graph() -> None:
    budget = BudgetTracker(max_steps=20, max_sources=12, max_runtime_seconds=0)
    deps = AgentDependencies(MockLLMProvider(), MockSearchProvider(), budget)

    result = LangGraphAgentRunner(deps).run(_state())

    assert result["status"] == RunStatus.FAILED
    assert result["error_code"] == "time_budget_exceeded"


def test_source_budget_caps_collected_sources() -> None:
    budget = BudgetTracker(max_steps=20, max_sources=1, max_runtime_seconds=600)
    deps = AgentDependencies(MockLLMProvider(), MockSearchProvider(), budget)

    result = LangGraphAgentRunner(deps).run(_state())

    assert result["status"] == RunStatus.COMPLETED
    assert len(result["sources"]) == 1
    assert budget.sources_used == 1


def test_budget_tracks_usage() -> None:
    budget = BudgetTracker(max_steps=20, max_sources=12, max_runtime_seconds=600)
    budget.record_step()
    budget.record_sources(2)
    budget.record_llm("hello world")

    assert budget.steps_used == 1
    assert budget.sources_used == 2
    assert budget.llm_calls == 1
    assert budget.llm_chars == 11
    assert budget.stop_reason() is None
