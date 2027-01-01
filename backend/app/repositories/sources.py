"""SQLite repository for normalized sources."""

import json
import sqlite3
from datetime import datetime

from app.core.security import Actor
from app.schemas.sources import SourceRecord


def insert_source(
    connection: sqlite3.Connection,
    source_id: str,
    run_id: str,
    url: str,
    canonical_url: str,
    title: str | None,
    domain: str | None,
    retrieved_at: str,
    published_at: str | None,
    content_hash: str,
    metadata: dict[str, object],
) -> None:
    with connection:
        connection.execute(
            """
            INSERT INTO sources (
                id, run_id, url, canonical_url, title, domain, retrieved_at,
                published_at, content_hash, metadata_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source_id,
                run_id,
                url,
                canonical_url,
                title,
                domain,
                retrieved_at,
                published_at,
                content_hash,
                json.dumps(metadata),
            ),
        )


def canonical_urls_for_run(connection: sqlite3.Connection, run_id: str) -> set[str]:
    rows = connection.execute(
        "SELECT canonical_url FROM sources WHERE run_id = ?", (run_id,)
    ).fetchall()
    return {row[0] for row in rows}


def list_sources(connection: sqlite3.Connection, run_id: str, actor: Actor) -> list[SourceRecord]:
    rows = connection.execute(
        """
        SELECT s.* FROM sources s
        JOIN research_runs r ON r.id = s.run_id
        WHERE s.run_id = ? AND r.workspace_id = ? AND r.created_by_user_id = ?
        ORDER BY s.retrieved_at, s.id
        """,
        (run_id, actor.workspace_id, actor.user_id),
    ).fetchall()
    return [
        SourceRecord(
            id=row["id"],
            run_id=row["run_id"],
            url=row["url"],
            canonical_url=row["canonical_url"],
            title=row["title"],
            domain=row["domain"],
            retrieved_at=datetime.fromisoformat(row["retrieved_at"].replace("Z", "+00:00")),
            published_at=row["published_at"],
            content_hash=row["content_hash"],
            metadata=json.loads(row["metadata_json"]),
        )
        for row in rows
    ]
