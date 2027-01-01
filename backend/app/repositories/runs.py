"""SQLite repository for research runs, scoped to an actor."""

import json
import sqlite3
from datetime import UTC, datetime

from app.core.security import Actor
from app.domain.enums import Depth, OutputFormat, RunStatus
from app.schemas.runs import CreateRunRequest, RunConstraints, RunDetail, RunSummary


def utc_now() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_actor(connection: sqlite3.Connection, actor: Actor) -> None:
    """Ensure the dev actor's user and workspace rows exist for foreign keys."""
    now = utc_now()
    with connection:
        connection.execute(
            "INSERT OR IGNORE INTO users (id, email, created_at) VALUES (?, ?, ?)",
            (actor.user_id, f"{actor.user_id}@local.aura", now),
        )
        connection.execute(
            "INSERT OR IGNORE INTO workspaces (id, owner_user_id, name, created_at) "
            "VALUES (?, ?, ?, ?)",
            (actor.workspace_id, actor.user_id, "Default workspace", now),
        )


def _to_summary(row: sqlite3.Row) -> RunSummary:
    return RunSummary(
        id=row["id"],
        status=RunStatus(row["status"]),
        objective=row["objective"],
        depth=Depth(row["depth"]),
        output_format=OutputFormat(row["output_format"]),
        created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")),
        started_at=(
            datetime.fromisoformat(row["started_at"].replace("Z", "+00:00"))
            if row["started_at"]
            else None
        ),
        finished_at=(
            datetime.fromisoformat(row["finished_at"].replace("Z", "+00:00"))
            if row["finished_at"]
            else None
        ),
    )


def insert_run(
    connection: sqlite3.Connection,
    run_id: str,
    actor: Actor,
    request: CreateRunRequest,
) -> RunDetail:
    now = utc_now()
    with connection:
        connection.execute(
            """
            INSERT INTO research_runs (
                id, workspace_id, created_by_user_id, objective, status, depth,
                output_format, constraints_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                actor.workspace_id,
                actor.user_id,
                request.objective,
                RunStatus.QUEUED.value,
                request.depth.value,
                request.output_format.value,
                request.constraints.model_dump_json(),
                now,
            ),
        )
    detail = get_run(connection, run_id, actor)
    if detail is None:
        raise RuntimeError("inserted run is not visible to its owner")
    return detail


def get_run(connection: sqlite3.Connection, run_id: str, actor: Actor) -> RunDetail | None:
    row = connection.execute(
        """
        SELECT * FROM research_runs
        WHERE id = ? AND workspace_id = ? AND created_by_user_id = ?
        """,
        (run_id, actor.workspace_id, actor.user_id),
    ).fetchone()
    if row is None:
        return None
    return _to_detail(row)


def _to_detail(row: sqlite3.Row) -> RunDetail:
    summary = _to_summary(row)
    return RunDetail(
        **summary.model_dump(),
        constraints=RunConstraints.model_validate_json(row["constraints_json"]),
        plan=json.loads(row["plan_json"]) if row["plan_json"] else None,
        error_code=row["error_code"],
    )


def list_runs(
    connection: sqlite3.Connection, actor: Actor, limit: int, offset: int
) -> tuple[list[RunSummary], int]:
    where = "workspace_id = ? AND created_by_user_id = ?"
    params = (actor.workspace_id, actor.user_id)
    total = connection.execute(
        f"SELECT COUNT(*) FROM research_runs WHERE {where}", params
    ).fetchone()[0]
    rows = connection.execute(
        f"SELECT * FROM research_runs WHERE {where} "
        "ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?",
        (*params, limit, offset),
    ).fetchall()
    return [_to_summary(row) for row in rows], total


def update_run_status(
    connection: sqlite3.Connection,
    run_id: str,
    actor: Actor,
    status: RunStatus,
    error_code: str | None = None,
) -> RunDetail | None:
    now = utc_now()
    started_at = now if status == RunStatus.RUNNING else None
    finished_at = (
        now if status in (RunStatus.COMPLETED, RunStatus.CANCELLED, RunStatus.FAILED) else None
    )
    with connection:
        connection.execute(
            """
            UPDATE research_runs
            SET status = ?, error_code = ?,
                started_at = COALESCE(started_at, ?),
                finished_at = COALESCE(finished_at, ?)
            WHERE id = ? AND workspace_id = ? AND created_by_user_id = ?
            """,
            (
                status.value,
                error_code,
                started_at,
                finished_at,
                run_id,
                actor.workspace_id,
                actor.user_id,
            ),
        )
    return get_run(connection, run_id, actor)
