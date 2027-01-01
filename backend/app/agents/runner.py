"""AgentRunner interface and LangGraph implementation (ADR-003)."""

from abc import ABC, abstractmethod
from typing import cast

from langgraph.graph import END, StateGraph

from app.agents.state import ResearchState
from app.domain.enums import RunStatus
from app.providers.base import LLMProvider
from app.services.planning import generate_plan


class AgentRunner(ABC):
    """Domain-facing orchestration contract; framework details stay behind it."""

    @abstractmethod
    def run(self, state: ResearchState) -> ResearchState:
        raise NotImplementedError


class LangGraphAgentRunner(AgentRunner):
    """Bounded LangGraph workflow with a schema-valid plan step."""

    def __init__(self, llm: LLMProvider) -> None:
        self._llm = llm
        graph = StateGraph(ResearchState)
        graph.add_node("validate", self._validate)
        graph.add_node("plan", self._plan)
        graph.set_entry_point("validate")
        graph.add_edge("validate", "plan")
        graph.add_edge("plan", END)
        self._graph = graph.compile()

    def _validate(self, state: ResearchState) -> ResearchState:
        objective = state.get("objective", "").strip()
        if len(objective) < 3:
            return {**state, "status": RunStatus.FAILED, "error_code": "invalid_objective"}
        return {**state, "status": RunStatus.RUNNING, "step_count": state.get("step_count", 0) + 1}

    def _plan(self, state: ResearchState) -> ResearchState:
        if state.get("status") == RunStatus.FAILED:
            return state
        constraints = state.get("constraints")
        if constraints is None:
            return {**state, "status": RunStatus.FAILED, "error_code": "missing_constraints"}
        plan = generate_plan(state["objective"], constraints, self._llm)
        return {
            **state,
            "plan": plan,
            "step_count": state.get("step_count", 0) + 1,
            "status": RunStatus.COMPLETED,
        }

    def run(self, state: ResearchState) -> ResearchState:
        return cast(ResearchState, self._graph.invoke(state))
