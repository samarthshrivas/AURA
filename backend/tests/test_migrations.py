"""Tests for versioned SQLite migrations."""

import sqlite3

import pytest

from app.core.database import connect
from app.repositories.migrations import apply_migrations, get_applied_migrations

EXPECTED_TABLES = {
    "users",
    "workspaces",
    "research_runs",
    "run_events",
    "research_steps",
    "sources",
    "evidence",
    "artifacts",
    "approvals",
    "run_checkpoints",
    "idempotency_keys",
    "documents",
    "document_chunks",
    "document_chunks_fts",
    "schema_migrations",
}


def test_apply_migrations_creates_all_tables(tmp_path) -> None:
    db_file = tmp_path / "aura.db"
    with connect(f"sqlite:///{db_file.as_posix()}") as connection:
        applied = apply_migrations(connection)
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }

    assert applied == ["0001_initial", "0002_checkpoints", "0003_idempotency", "0004_documents"]
    assert EXPECTED_TABLES.issubset(tables)


def test_apply_migrations_is_idempotent(tmp_path) -> None:
    db_file = tmp_path / "aura.db"
    with connect(f"sqlite:///{db_file.as_posix()}") as connection:
        assert apply_migrations(connection) == [
            "0001_initial",
            "0002_checkpoints",
            "0003_idempotency",
            "0004_documents",
        ]
        assert apply_migrations(connection) == []
        assert get_applied_migrations(connection) == [
            "0001_initial",
            "0002_checkpoints",
            "0003_idempotency",
            "0004_documents",
        ]


def test_foreign_keys_are_enforced(tmp_path) -> None:
    db_file = tmp_path / "aura.db"
    with connect(f"sqlite:///{db_file.as_posix()}") as connection:
        apply_migrations(connection)
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO workspaces (id, owner_user_id, name, created_at) "
                "VALUES ('w1', 'missing-user', 'Test', '2027-01-01T00:00:00Z')"
            )
