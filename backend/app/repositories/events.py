"""SQLite repository for persisted, replayable run events."""

import json
import sqlite3
from datetime import datetime

from app.domain.enums import EventType
from app.repositories.runs import utc_now
from app.schemas.events import RunEvent


def append_event(
    connection: sqlite3.Connection,
    run_id: str,
    event_type: EventType,
    payload: dict[str, object],
) -> int:
    """Persist a redacted event and return its monotonic sequence number."""
    with connection:
        cursor = connection.execute(
            "INSERT INTO run_events (run_id, event_type, payload_json, created_at) "
            "VALUES (?, ?, ?, ?)",
            (run_id, event_type.value, json.dumps(payload), utc_now()),
        )
    return int(cursor.lastrowid or 0)


def list_events(
    connection: sqlite3.Connection,
    run_id: str,
    after_sequence: int = 0,
    limit: int = 100,
) -> list[RunEvent]:
    """Return persisted events with sequence greater than after_sequence."""
    rows = connection.execute(
        "SELECT * FROM run_events WHERE run_id = ? AND sequence > ? ORDER BY sequence ASC LIMIT ?",
        (run_id, after_sequence, limit),
    ).fetchall()
    return [
        RunEvent(
            sequence=row["sequence"],
            run_id=row["run_id"],
            event_type=EventType(row["event_type"]),
            payload=json.loads(row["payload_json"]),
            created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")),
        )
        for row in rows
    ]
