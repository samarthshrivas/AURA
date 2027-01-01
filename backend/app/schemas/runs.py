"""Typed API schemas for research runs."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.domain.enums import Depth, OutputFormat, RunStatus


class RunConstraints(BaseModel):
    max_sources: int = Field(default=12, ge=1, le=100)
    max_steps: int = Field(default=20, ge=1, le=100)
    max_runtime_seconds: int = Field(default=600, ge=10, le=3600)


class CreateRunRequest(BaseModel):
    objective: str = Field(min_length=3, max_length=2000)
    depth: Depth = Depth.STANDARD
    output_format: OutputFormat = OutputFormat.TECHNICAL_REPORT
    constraints: RunConstraints = Field(default_factory=RunConstraints)

    @field_validator("objective")
    @classmethod
    def objective_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("objective must not be blank")
        return cleaned


class RunSummary(BaseModel):
    id: str
    status: RunStatus
    objective: str
    depth: Depth
    output_format: OutputFormat
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None


class RunDetail(RunSummary):
    constraints: RunConstraints
    plan: dict[str, object] | None = None
    error_code: str | None = None


class RunListResponse(BaseModel):
    items: list[RunSummary]
    total: int
    limit: int
    offset: int


class CancelRunResponse(BaseModel):
    id: str
    status: RunStatus
