"""On-demand SQLite database access (no external service required)."""

import sqlite3
from contextlib import closing
from pathlib import Path

from app.core.config import get_database_url

SQLITE_PREFIX = "sqlite:///"


def resolve_sqlite_path(database_url: str) -> str | None:
    """Resolve a sqlite:/// URL to a filesystem path, or None for in-memory."""
    if not database_url.startswith(SQLITE_PREFIX):
        raise ValueError("Only sqlite:/// URLs are supported for on-demand storage")
    target = database_url[len(SQLITE_PREFIX) :]
    if target in ("", ":memory:"):
        return None
    return target


def connect(database_url: str | None = None) -> sqlite3.Connection:
    """Open a connection, creating the SQLite file and parent directory on demand."""
    url = database_url if database_url is not None else get_database_url()
    path = resolve_sqlite_path(url)
    if path is not None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path if path is not None else ":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def check_health(database_url: str | None = None) -> bool:
    """Return True when the database responds to a trivial query."""
    try:
        with closing(connect(database_url)) as connection:
            connection.execute("SELECT 1").fetchone()
        return True
    except (sqlite3.Error, OSError, ValueError):
        return False
