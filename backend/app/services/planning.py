"""Bounded plan generation using an LLM provider adapter."""

from app.providers.base import LLMProvider
from app.schemas.plan import MAX_PLAN_STEPS, PlanStep, ResearchPlan
from app.schemas.runs import RunConstraints

BASE_STEPS: tuple[tuple[str, str, str], ...] = (
    ("discover", "Collect relevant sources", "search"),
    ("synthesize", "Draft evidence-backed findings", "synthesize"),
    ("verify", "Validate claims and citations", "verify"),
)


def generate_plan(objective: str, constraints: RunConstraints, llm: LLMProvider) -> ResearchPlan:
    """Create a schema-valid plan bounded by the run's step budget."""
    cleaned = objective.strip()
    if len(cleaned) < 3:
        raise ValueError("objective must be at least 3 characters")

    summary = llm.generate(f"Create a bounded research plan for: {cleaned}", max_tokens=200).text
    limit = min(constraints.max_steps, MAX_PLAN_STEPS)
    steps = [
        PlanStep(
            key=key,
            title=title,
            action=action,  # type: ignore[arg-type]
            query=cleaned if action == "search" else None,
        )
        for key, title, action in BASE_STEPS[:limit]
    ]
    return ResearchPlan(objective=cleaned, summary=summary, steps=steps)
