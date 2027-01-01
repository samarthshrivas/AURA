"""Typed schemas for bounded research plans."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

MAX_PLAN_STEPS = 20


class PlanStep(BaseModel):
    key: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=200)
    action: Literal["search", "synthesize", "verify"]
    query: str | None = Field(default=None, max_length=500)


class ResearchPlan(BaseModel):
    objective: str = Field(min_length=3, max_length=2000)
    summary: str = Field(max_length=1000)
    steps: list[PlanStep] = Field(min_length=1, max_length=MAX_PLAN_STEPS)

    @field_validator("steps")
    @classmethod
    def step_keys_unique(cls, steps: list[PlanStep]) -> list[PlanStep]:
        keys = [step.key for step in steps]
        if len(keys) != len(set(keys)):
            raise ValueError("plan step keys must be unique")
        return steps
