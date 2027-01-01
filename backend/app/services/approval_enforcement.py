"""Server-side approval enforcement for consequential actions."""

import sqlite3
from datetime import UTC, datetime

from app.core.security import Actor
from app.domain.enums import ApprovalStatus
from app.repositories import approvals as approval_repo
from app.tools.registry import ToolAction, ToolPermissionError, ToolRegistry, hash_arguments


def verify_approval(
    connection: sqlite3.Connection,
    approval_id: str,
    actor: Actor,
    action_type: str,
    target: str,
    arguments: dict[str, object],
) -> None:
    """Re-check a persisted approval against exact action, target, arguments, user, expiry."""
    approval = approval_repo.get_approval(connection, approval_id, actor)
    if approval is None:
        raise ToolPermissionError("approval not found")
    if approval.status != ApprovalStatus.APPROVED:
        raise ToolPermissionError("approval not granted")
    if approval.expires_at <= datetime.now(UTC):
        raise ToolPermissionError("approval expired")
    if (
        approval.action_type != action_type
        or approval.target != target
        or approval.arguments_hash != hash_arguments(arguments)
    ):
        raise ToolPermissionError("approval does not match requested action")


def execute_with_approval(
    connection: sqlite3.Connection,
    registry: ToolRegistry,
    tool_name: str,
    arguments: dict[str, object],
    actor: Actor,
    approval_id: str | None = None,
) -> object:
    """Execute a read tool directly, or a write tool only with a matching approval."""
    spec = registry.get(tool_name)
    if spec is None or spec.action == ToolAction.BLOCKED:
        raise ToolPermissionError(f"tool not allowed: {tool_name}")
    if spec.action == ToolAction.READ:
        return registry.execute(tool_name, arguments).output
    if approval_id is None:
        raise ToolPermissionError("explicit approval required")
    verify_approval(connection, approval_id, actor, tool_name, tool_name, arguments)
    return registry.execute(tool_name, arguments, allow_write=True).output
