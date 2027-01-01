"""Tests for bounded retries and idempotent execution."""

import pytest

from app.core.database import connect
from app.repositories.migrations import apply_migrations
from app.services.idempotency import execute_idempotent
from app.services.retry import retry_transient


def test_retry_transient_succeeds_after_failures() -> None:
    calls = 0

    def flaky() -> str:
        nonlocal calls
        calls += 1
        if calls < 3:
            raise TimeoutError("temporary")
        return "ok"

    assert retry_transient(flaky, attempts=3, base_delay_seconds=0) == "ok"
    assert calls == 3


def test_retry_transient_stops_after_attempts() -> None:
    calls = 0

    def always_fails() -> None:
        nonlocal calls
        calls += 1
        raise ConnectionError("down")

    with pytest.raises(ConnectionError):
        retry_transient(always_fails, attempts=2, base_delay_seconds=0)
    assert calls == 2


def test_retry_does_not_retry_permanent_errors() -> None:
    calls = 0

    def invalid() -> None:
        nonlocal calls
        calls += 1
        raise ValueError("bad input")

    with pytest.raises(ValueError):
        retry_transient(invalid, attempts=3, base_delay_seconds=0)
    assert calls == 1


def test_idempotent_execution_prevents_duplicate_side_effects(tmp_path) -> None:
    calls = 0

    def side_effect() -> dict[str, str]:
        nonlocal calls
        calls += 1
        return {"status": "sent"}

    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        first, created_first = execute_idempotent(connection, "key-1", "send", side_effect)
        second, created_second = execute_idempotent(connection, "key-1", "send", side_effect)

    assert first == second == {"status": "sent"}
    assert created_first is True
    assert created_second is False
    assert calls == 1


def test_idempotency_key_scope_mismatch_rejected(tmp_path) -> None:
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        execute_idempotent(connection, "key-1", "send", lambda: "ok")
        with pytest.raises(ValueError, match="scope"):
            execute_idempotent(connection, "key-1", "delete", lambda: "bad")
