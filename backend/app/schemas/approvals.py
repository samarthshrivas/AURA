"""Typed schemas for persisted human approvals."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.domain.enums import ApprovalStatus


class CreateApprovalRequest(BaseModel):
    run_id: str = Field(min_length=1)
    action_type: str = Field(min_length=1, max_length=100)
    target: str = Field(min_length=1, max_length=1000)
    arguments: dict[str, object] = Field(default_factory=dict)


class ApprovalDecisionRequest(BaseModel):
    decision: Literal["approve", "reject"]


class ApprovalResponse(BaseModel):
    id: str
    run_id: str
    user_id: str
    action_type: str
    target: str
    arguments_hash: str
    status: ApprovalStatus
    expires_at: datetime
    decided_at: datetime | None = None
