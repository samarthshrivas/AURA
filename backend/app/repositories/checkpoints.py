"""SQLite repository for persisted graph checkpoints."""

import sqlite3
import uuid

from app.agents.state import ResearchState, deserialize_state, serialize_state
from app.core.security import Actor
from app.repositories.runs import utc_now


def save_checkpoint(
    connection: sqlite3.Connection, run_id: str, node: str, state: ResearchState
) -> str:
    checkpoint_id = str(uuid.uuid4())
    with connection:
        connection.execute(
            "INSERT INTO run_checkpoints (id, run_id, node, state_json, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (checkpoint_id, run_id, node, serialize_state(state), utc_now()),
        )
    return checkpoint_id


def load_latest_checkpoint(
    connection: sqlite3.Connection, run_id: str, actor: Actor
) -> tuple[str, ResearchState] | None:
    row = connection.execute(
        """
        SELECT c.node, c.state_json FROM run_checkpoints c
        JOIN research_runs r ON r.id = c.run_id
        WHERE c.run_id = ? AND r.workspace_id = ? AND r.created_by_user_id = ?
        ORDER BY c.created_at DESC, c.id DESC LIMIT 1
        """,
        (run_id, actor.workspace_id, actor.user_id),
    ).fetchone()
    if row is None:
        return None
    return row["node"], deserialize_state(row["state_json"])
