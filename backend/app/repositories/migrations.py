"""Versioned SQLite schema migrations.

Each migration is applied once, in order, and recorded in `schema_migrations`.
Schema changes require a new migration entry rather than editing an existing one.
"""

import sqlite3
from collections.abc import Sequence

Migration = tuple[str, str]

MIGRATIONS: Sequence[Migration] = [
    (
        "0001_initial",
        """
        CREATE TABLE users (
            id TEXT PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL
        );

        CREATE TABLE workspaces (
            id TEXT PRIMARY KEY,
            owner_user_id TEXT NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE research_runs (
            id TEXT PRIMARY KEY,
            workspace_id TEXT NOT NULL REFERENCES workspaces(id),
            created_by_user_id TEXT NOT NULL REFERENCES users(id),
            objective TEXT NOT NULL,
            status TEXT NOT NULL,
            depth TEXT NOT NULL,
            output_format TEXT NOT NULL,
            constraints_json TEXT NOT NULL,
            plan_json TEXT,
            error_code TEXT,
            created_at TEXT NOT NULL,
            started_at TEXT,
            finished_at TEXT
        );

        CREATE INDEX idx_research_runs_workspace ON research_runs(workspace_id, created_at);

        CREATE TABLE run_events (
            sequence INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL REFERENCES research_runs(id),
            event_type TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE INDEX idx_run_events_run ON run_events(run_id, sequence);

        CREATE TABLE research_steps (
            id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL REFERENCES research_runs(id),
            step_key TEXT NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL,
            input_summary TEXT,
            output_summary TEXT,
            started_at TEXT,
            finished_at TEXT
        );

        CREATE INDEX idx_research_steps_run ON research_steps(run_id);

        CREATE TABLE sources (
            id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL REFERENCES research_runs(id),
            url TEXT NOT NULL,
            canonical_url TEXT,
            title TEXT,
            domain TEXT,
            retrieved_at TEXT NOT NULL,
            published_at TEXT,
            content_hash TEXT,
            metadata_json TEXT NOT NULL
        );

        CREATE INDEX idx_sources_run ON sources(run_id);

        CREATE TABLE evidence (
            id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL REFERENCES sources(id),
            snippet TEXT NOT NULL,
            location_hint TEXT,
            claim_relation TEXT
        );

        CREATE INDEX idx_evidence_source ON evidence(source_id);

        CREATE TABLE artifacts (
            id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL REFERENCES research_runs(id),
            artifact_type TEXT NOT NULL,
            storage_key TEXT,
            content TEXT,
            mime_type TEXT,
            created_at TEXT NOT NULL
        );

        CREATE INDEX idx_artifacts_run ON artifacts(run_id);

        CREATE TABLE approvals (
            id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL REFERENCES research_runs(id),
            user_id TEXT NOT NULL REFERENCES users(id),
            action_type TEXT NOT NULL,
            target TEXT NOT NULL,
            arguments_hash TEXT NOT NULL,
            status TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            decided_at TEXT
        );

        CREATE INDEX idx_approvals_run ON approvals(run_id);
        """,
    ),
    (
        "0002_checkpoints",
        """
        CREATE TABLE run_checkpoints (
            id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL REFERENCES research_runs(id),
            node TEXT NOT NULL,
            state_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE INDEX idx_run_checkpoints_run ON run_checkpoints(run_id, created_at);
        """,
    ),
    (
        "0003_idempotency",
        """
        CREATE TABLE idempotency_keys (
            key TEXT PRIMARY KEY,
            scope TEXT NOT NULL,
            response_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """,
    ),
    (
        "0004_documents",
        """
        CREATE TABLE documents (
            id TEXT PRIMARY KEY,
            workspace_id TEXT NOT NULL REFERENCES workspaces(id),
            owner_user_id TEXT NOT NULL REFERENCES users(id),
            filename TEXT NOT NULL,
            mime_type TEXT NOT NULL,
            size_bytes INTEGER NOT NULL,
            storage_path TEXT NOT NULL,
            content BLOB,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE INDEX idx_documents_workspace ON documents(workspace_id, created_at);

        CREATE TABLE document_chunks (
            id TEXT PRIMARY KEY,
            document_id TEXT NOT NULL REFERENCES documents(id),
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            page INTEGER,
            section TEXT
        );

        CREATE INDEX idx_document_chunks_doc ON document_chunks(document_id, chunk_index);

        CREATE VIRTUAL TABLE document_chunks_fts USING fts5(
            chunk_id UNINDEXED, document_id UNINDEXED, page UNINDEXED, section UNINDEXED, text
        );
        """,
    ),
]


def get_applied_migrations(connection: sqlite3.Connection) -> list[str]:
    """Return applied migration versions in order."""
    row = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_migrations'"
    ).fetchone()
    if row is None:
        return []
    return [
        record[0]
        for record in connection.execute(
            "SELECT version FROM schema_migrations ORDER BY applied_at, version"
        ).fetchall()
    ]


def apply_migrations(connection: sqlite3.Connection) -> list[str]:
    """Apply pending migrations and return the newly applied versions."""
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version TEXT PRIMARY KEY,
            applied_at TEXT NOT NULL
        )
        """
    )
    applied = set(get_applied_migrations(connection))
    newly_applied: list[str] = []
    for version, sql in MIGRATIONS:
        if version in applied:
            continue
        with connection:
            connection.executescript(sql)
            connection.execute(
                "INSERT INTO schema_migrations (version, applied_at) "
                "VALUES (?, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))",
                (version,),
            )
        newly_applied.append(version)
    return newly_applied
