"""Domain enums shared by schemas, persistence, and services."""

from enum import StrEnum


class RunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    FAILED = "failed"


class StepStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class Depth(StrEnum):
    QUICK = "quick"
    STANDARD = "standard"
    DEEP = "deep"


class OutputFormat(StrEnum):
    TECHNICAL_REPORT = "technical_report"
    BRIEF = "brief"
    COMPARISON = "comparison"


class EventType(StrEnum):
    RUN_STATUS = "run.status"
    PLAN_CREATED = "plan.created"
    STEP_STARTED = "step.started"
    STEP_COMPLETED = "step.completed"
    SOURCE_DISCOVERED = "source.discovered"
    APPROVAL_REQUIRED = "approval.required"
    ARTIFACT_CREATED = "artifact.created"
    RUN_ERROR = "run.error"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
