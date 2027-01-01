"""AgentRunner interface and LangGraph implementation (ADR-003)."""

from abc import ABC, abstractmethod
from typing import cast

from langgraph.graph import END, StateGraph

from app.agents.nodes import (
    AgentDependencies,
    planner_node,
    researcher_node,
    synthesizer_node,
    verifier_node,
)
from app.agents.state import ResearchState
from app.domain.enums import RunStatus


class AgentRunner(ABC):
    """Domain-facing orchestration contract; framework details stay behind it."""

    @abstractmethod
    def run(self, state: ResearchState) -> ResearchState:
        raise NotImplementedError


class LangGraphAgentRunner(AgentRunner):
    """Bounded LangGraph workflow: validate -> plan -> research -> synthesize -> verify."""

    def __init__(self, deps: AgentDependencies) -> None:
        self._deps = deps
        graph = StateGraph(ResearchState)
        graph.add_node("validate", self._validate)
        graph.add_node("planner", self._planner)
        graph.add_node("researcher", self._researcher)
        graph.add_node("synthesizer", self._synthesizer)
        graph.add_node("verifier", self._verifier)
        graph.set_entry_point("validate")
        graph.add_edge("validate", "planner")
        graph.add_edge("planner", "researcher")
        graph.add_edge("researcher", "synthesizer")
        graph.add_edge("synthesizer", "verifier")
        graph.add_edge("verifier", END)
        self._graph = graph.compile()

    def _validate(self, state: ResearchState) -> ResearchState:
        objective = state.get("objective", "").strip()
        if len(objective) < 3:
            return {**state, "status": RunStatus.FAILED, "error_code": "invalid_objective"}
        return {**state, "status": RunStatus.RUNNING, "step_count": state.get("step_count", 0) + 1}

    def _planner(self, state: ResearchState) -> ResearchState:
        if state.get("status") == RunStatus.FAILED:
            return state
        return planner_node(state, self._deps)

    def _researcher(self, state: ResearchState) -> ResearchState:
        if state.get("status") == RunStatus.FAILED:
            return state
        return researcher_node(state, self._deps)

    def _synthesizer(self, state: ResearchState) -> ResearchState:
        if state.get("status") == RunStatus.FAILED:
            return state
        return synthesizer_node(state, self._deps)

    def _verifier(self, state: ResearchState) -> ResearchState:
        if state.get("status") == RunStatus.FAILED:
            return state
        return verifier_node(state, self._deps)

    def run(self, state: ResearchState) -> ResearchState:
        return cast(ResearchState, self._graph.invoke(state))
