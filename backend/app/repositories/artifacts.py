"""SQLite repository for persisted run artifacts."""

import sqlite3
from datetime import datetime

from app.core.security import Actor
from app.repositories.runs import utc_now
from app.schemas.report import ResearchReport


def insert_artifact(
    connection: sqlite3.Connection,
    artifact_id: str,
    run_id: str,
    artifact_type: str,
    content: str,
    mime_type: str,
) -> None:
    with connection:
        connection.execute(
            "INSERT INTO artifacts (id, run_id, artifact_type, content, mime_type, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (artifact_id, run_id, artifact_type, content, mime_type, utc_now()),
        )


def get_report_artifact(
    connection: sqlite3.Connection, run_id: str, actor: Actor
) -> ResearchReport | None:
    row = connection.execute(
        """
        SELECT a.content FROM artifacts a
        JOIN research_runs r ON r.id = a.run_id
        WHERE a.run_id = ? AND a.artifact_type = 'report'
          AND r.workspace_id = ? AND r.created_by_user_id = ?
        ORDER BY a.created_at DESC, a.id DESC LIMIT 1
        """,
        (run_id, actor.workspace_id, actor.user_id),
    ).fetchone()
    if row is None:
        return None
    return ResearchReport.model_validate_json(row["content"])


def get_report_created_at(
    connection: sqlite3.Connection, run_id: str, actor: Actor
) -> datetime | None:
    row = connection.execute(
        """
        SELECT a.created_at FROM artifacts a
        JOIN research_runs r ON r.id = a.run_id
        WHERE a.run_id = ? AND a.artifact_type = 'report'
          AND r.workspace_id = ? AND r.created_by_user_id = ?
        ORDER BY a.created_at DESC, a.id DESC LIMIT 1
        """,
        (run_id, actor.workspace_id, actor.user_id),
    ).fetchone()
    return datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")) if row else None
