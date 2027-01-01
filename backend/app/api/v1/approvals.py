"""Approval API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.database import connect
from app.core.security import Actor, get_current_actor
from app.repositories import approvals as approval_repo
from app.schemas.approvals import ApprovalResponse

router = APIRouter(prefix="/approvals", tags=["approvals"])
CurrentActor = Annotated[Actor, Depends(get_current_actor)]


@router.get("/{approval_id}", response_model=ApprovalResponse)
def get_approval(approval_id: str, actor: CurrentActor) -> ApprovalResponse:
    with connect() as connection:
        approval = approval_repo.get_approval(connection, approval_id, actor)
    if approval is None:
        raise HTTPException(status_code=404, detail="approval not found")
    return approval


@router.post("/{approval_id}/approve", response_model=ApprovalResponse)
def approve(approval_id: str, actor: CurrentActor) -> ApprovalResponse:
    with connect() as connection:
        approval = approval_repo.decide_approval(connection, approval_id, actor, "approve")
    if approval is None:
        raise HTTPException(status_code=404, detail="approval not found")
    return approval


@router.post("/{approval_id}/reject", response_model=ApprovalResponse)
def reject(approval_id: str, actor: CurrentActor) -> ApprovalResponse:
    with connect() as connection:
        approval = approval_repo.decide_approval(connection, approval_id, actor, "reject")
    if approval is None:
        raise HTTPException(status_code=404, detail="approval not found")
    return approval
