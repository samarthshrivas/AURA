"""AgentRunner interface and LangGraph implementation (ADR-003)."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import cast

from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph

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

    NODE_ORDER = ("validate", "planner", "researcher", "synthesizer", "verifier")

    def __init__(self, deps: AgentDependencies) -> None:
        self._deps = deps
        self._graph = self._compile(entry_point="validate")

    def _compile(self, entry_point: str) -> CompiledStateGraph[ResearchState, None, ResearchState]:
        graph = StateGraph(ResearchState)
        graph.add_node("validate", self._validate)
        graph.add_node("planner", self._planner)
        graph.add_node("researcher", self._researcher)
        graph.add_node("synthesizer", self._synthesizer)
        graph.add_node("verifier", self._verifier)
        graph.set_entry_point(entry_point)
        graph.add_edge("validate", "planner")
        graph.add_edge("planner", "researcher")
        graph.add_edge("researcher", "synthesizer")
        graph.add_edge("synthesizer", "verifier")
        graph.add_edge("verifier", END)
        return graph.compile()

    def _validate(self, state: ResearchState) -> ResearchState:
        objective = state.get("objective", "").strip()
        if len(objective) < 3:
            return {**state, "status": RunStatus.FAILED, "error_code": "invalid_objective"}
        return {**state, "status": RunStatus.RUNNING, "step_count": state.get("step_count", 0) + 1}

    def _guard(self, state: ResearchState) -> ResearchState | None:
        if state.get("status") == RunStatus.FAILED:
            return state
        budget = self._deps.budget
        if budget is not None:
            reason = budget.stop_reason()
            if reason is not None:
                return {**state, "status": RunStatus.FAILED, "error_code": reason}
            budget.record_step()
        return None

    def _planner(self, state: ResearchState) -> ResearchState:
        blocked = self._guard(state)
        return blocked if blocked is not None else planner_node(state, self._deps)

    def _researcher(self, state: ResearchState) -> ResearchState:
        blocked = self._guard(state)
        return blocked if blocked is not None else researcher_node(state, self._deps)

    def _synthesizer(self, state: ResearchState) -> ResearchState:
        blocked = self._guard(state)
        return blocked if blocked is not None else synthesizer_node(state, self._deps)

    def _verifier(self, state: ResearchState) -> ResearchState:
        blocked = self._guard(state)
        return blocked if blocked is not None else verifier_node(state, self._deps)

    def run(self, state: ResearchState) -> ResearchState:
        return cast(ResearchState, self._graph.invoke(state))

    def run_from(self, state: ResearchState, start_node: str) -> ResearchState:
        """Resume execution starting at a specific node."""
        if start_node not in self.NODE_ORDER:
            raise ValueError(f"unknown graph node: {start_node}")
        graph = self._compile(entry_point=start_node)
        return cast(ResearchState, graph.invoke(state))

    def run_with_checkpoints(
        self,
        state: ResearchState,
        save_checkpoint: Callable[[str, ResearchState], None],
    ) -> ResearchState:
        """Execute the graph, persisting state after each node for resume."""
        current = dict(state)
        for update in self._graph.stream(state, stream_mode="updates"):
            for node_name, node_state in update.items():
                current.update(node_state)
                save_checkpoint(node_name, cast(ResearchState, current))
        return cast(ResearchState, current)
