"""Enforce step, source, time, and usage budgets during a run."""

import time
from dataclasses import dataclass, field


@dataclass
class BudgetTracker:
    max_steps: int
    max_sources: int
    max_runtime_seconds: int
    started_at: float = field(default_factory=time.monotonic)
    steps_used: int = 0
    sources_used: int = 0
    llm_calls: int = 0
    llm_chars: int = 0

    def time_exceeded(self) -> bool:
        return (time.monotonic() - self.started_at) >= self.max_runtime_seconds

    def step_exceeded(self) -> bool:
        return self.steps_used >= self.max_steps

    def source_exceeded(self, additional: int = 0) -> bool:
        return self.sources_used + additional > self.max_sources

    def stop_reason(self) -> str | None:
        if self.time_exceeded():
            return "time_budget_exceeded"
        if self.step_exceeded():
            return "step_budget_exceeded"
        return None

    def record_step(self) -> None:
        self.steps_used += 1

    def record_sources(self, count: int) -> None:
        self.sources_used += count

    def record_llm(self, text: str) -> None:
        self.llm_calls += 1
        self.llm_chars += len(text)
