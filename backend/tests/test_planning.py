"""Tests for bounded plan generation."""

import pytest
from pydantic import ValidationError

from app.providers.mock_llm import MockLLMProvider
from app.schemas.plan import MAX_PLAN_STEPS, PlanStep, ResearchPlan
from app.schemas.runs import RunConstraints
from app.services.planning import generate_plan


def test_generate_plan_is_bounded_and_schema_valid() -> None:
    plan = generate_plan(
        "Compare open-source LLMs", RunConstraints(max_steps=20), MockLLMProvider()
    )

    assert isinstance(plan, ResearchPlan)
    assert len(plan.steps) == 3
    assert plan.steps[0].action == "search"
    assert plan.steps[0].query == "Compare open-source LLMs"
    assert plan.summary


def test_generate_plan_respects_small_step_budget() -> None:
    plan = generate_plan("Compare open-source LLMs", RunConstraints(max_steps=1), MockLLMProvider())
    assert len(plan.steps) == 1


def test_generate_plan_caps_at_max_plan_steps() -> None:
    plan = generate_plan(
        "Compare open-source LLMs", RunConstraints(max_steps=100), MockLLMProvider()
    )
    assert len(plan.steps) <= MAX_PLAN_STEPS


def test_generate_plan_rejects_short_objective() -> None:
    with pytest.raises(ValueError, match="at least 3 characters"):
        generate_plan("ab", RunConstraints(), MockLLMProvider())


def test_plan_rejects_duplicate_step_keys() -> None:
    step = PlanStep(key="same", title="Step", action="search")
    with pytest.raises(ValidationError, match="unique"):
        ResearchPlan(objective="Valid objective", summary="s", steps=[step, step])
