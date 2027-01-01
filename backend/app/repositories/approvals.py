"""SQLite repository for persisted approvals."""

import sqlite3
import uuid
from datetime import UTC, datetime, timedelta
from typing import Literal

from app.core.security import Actor
from app.domain.enums import ApprovalStatus
from app.schemas.approvals import ApprovalResponse
from app.tools.registry import hash_arguments

DEFAULT_APPROVAL_TTL_SECONDS = 900


def _to_response(row: sqlite3.Row) -> ApprovalResponse:
    return ApprovalResponse(
        id=row["id"],
        run_id=row["run_id"],
        user_id=row["user_id"],
        action_type=row["action_type"],
        target=row["target"],
        arguments_hash=row["arguments_hash"],
        status=ApprovalStatus(row["status"]),
        expires_at=datetime.fromisoformat(row["expires_at"].replace("Z", "+00:00")),
        decided_at=(
            datetime.fromisoformat(row["decided_at"].replace("Z", "+00:00"))
            if row["decided_at"]
            else None
        ),
    )


def create_approval(
    connection: sqlite3.Connection,
    run_id: str,
    actor: Actor,
    action_type: str,
    target: str,
    arguments: dict[str, object],
    ttl_seconds: int = DEFAULT_APPROVAL_TTL_SECONDS,
) -> ApprovalResponse:
    approval_id = str(uuid.uuid4())
    expires_at = (datetime.now(UTC) + timedelta(seconds=ttl_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
    with connection:
        connection.execute(
            """
            INSERT INTO approvals (
                id, run_id, user_id, action_type, target, arguments_hash, status, expires_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                approval_id,
                run_id,
                actor.user_id,
                action_type,
                target,
                hash_arguments(arguments),
                ApprovalStatus.PENDING.value,
                expires_at,
            ),
        )
    approval = get_approval(connection, approval_id, actor)
    assert approval is not None
    return approval


def get_approval(
    connection: sqlite3.Connection, approval_id: str, actor: Actor
) -> ApprovalResponse | None:
    row = connection.execute(
        """
        SELECT a.* FROM approvals a
        JOIN research_runs r ON r.id = a.run_id
        WHERE a.id = ? AND a.user_id = ? AND r.workspace_id = ? AND r.created_by_user_id = ?
        """,
        (approval_id, actor.user_id, actor.workspace_id, actor.user_id),
    ).fetchone()
    return _to_response(row) if row else None


def decide_approval(
    connection: sqlite3.Connection,
    approval_id: str,
    actor: Actor,
    decision: Literal["approve", "reject"],
) -> ApprovalResponse | None:
    approval = get_approval(connection, approval_id, actor)
    if approval is None:
        return None
    now = datetime.now(UTC)
    if approval.status != ApprovalStatus.PENDING or approval.expires_at <= now:
        return approval
    status = ApprovalStatus.APPROVED if decision == "approve" else ApprovalStatus.REJECTED
    with connection:
        connection.execute(
            "UPDATE approvals SET status = ?, decided_at = ? WHERE id = ?",
            (status.value, now.strftime("%Y-%m-%dT%H:%M:%SZ"), approval_id),
        )
    return get_approval(connection, approval_id, actor)
