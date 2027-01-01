"""SQLite repository for evidence snippets."""

import sqlite3

from app.core.security import Actor
from app.schemas.evidence import EvidenceRecord


def insert_evidence(
    connection: sqlite3.Connection,
    evidence_id: str,
    source_id: str,
    snippet: str,
    location_hint: str | None = None,
    claim_relation: str | None = None,
) -> None:
    with connection:
        connection.execute(
            "INSERT INTO evidence (id, source_id, snippet, location_hint, claim_relation) "
            "VALUES (?, ?, ?, ?, ?)",
            (evidence_id, source_id, snippet, location_hint, claim_relation),
        )


def existing_snippets(connection: sqlite3.Connection, source_id: str) -> set[str]:
    rows = connection.execute(
        "SELECT snippet FROM evidence WHERE source_id = ?", (source_id,)
    ).fetchall()
    return {row[0] for row in rows}


def list_evidence_for_run(
    connection: sqlite3.Connection, run_id: str, actor: Actor
) -> list[EvidenceRecord]:
    rows = connection.execute(
        """
        SELECT e.* FROM evidence e
        JOIN sources s ON s.id = e.source_id
        JOIN research_runs r ON r.id = s.run_id
        WHERE s.run_id = ? AND r.workspace_id = ? AND r.created_by_user_id = ?
        ORDER BY e.id
        """,
        (run_id, actor.workspace_id, actor.user_id),
    ).fetchall()
    return [
        EvidenceRecord(
            id=row["id"],
            source_id=row["source_id"],
            snippet=row["snippet"],
            location_hint=row["location_hint"],
            claim_relation=row["claim_relation"],
        )
        for row in rows
    ]
