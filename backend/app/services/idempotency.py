"""Persisted idempotency keys to prevent duplicate side effects on retries."""

import json
import sqlite3
from collections.abc import Callable
from typing import TypeVar

from app.repositories.runs import utc_now

T = TypeVar("T")


def execute_idempotent(
    connection: sqlite3.Connection,
    key: str,
    scope: str,
    operation: Callable[[], T],
) -> tuple[T, bool]:
    """Return cached result for a known key, else execute once and persist the result."""
    row = connection.execute(
        "SELECT scope, response_json FROM idempotency_keys WHERE key = ?", (key,)
    ).fetchone()
    if row is not None:
        if row["scope"] != scope:
            raise ValueError("idempotency key belongs to a different scope")
        return json.loads(row["response_json"]), False

    result = operation()
    with connection:
        connection.execute(
            "INSERT INTO idempotency_keys (key, scope, response_json, created_at) "
            "VALUES (?, ?, ?, ?)",
            (key, scope, json.dumps(result, default=str), utc_now()),
        )
    return result, True
