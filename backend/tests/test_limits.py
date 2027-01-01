"""Tests for rate limits, quotas, and retention cleanup."""

from fastapi.testclient import TestClient

from app.core.database import connect
from app.core.limits import QuotaConfig, RateLimiter, rate_limiter
from app.core.security import get_current_actor
from app.main import app
from app.repositories import runs as run_repo
from app.repositories.migrations import apply_migrations
from app.services.retention import purge_expired_data


def test_rate_limiter_sliding_window() -> None:
    limiter = RateLimiter(window_seconds=60.0)
    assert limiter.allow("u1:create", 2, now=100.0) is True
    assert limiter.allow("u1:create", 2, now=101.0) is True
    assert limiter.allow("u1:create", 2, now=102.0) is False
    assert limiter.allow("u1:create", 2, now=161.0) is True


def test_create_run_rate_limit_returns_429(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")
    rate_limiter._hits.clear()
    client = TestClient(app)
    with client:
        for _ in range(QuotaConfig().max_runs_per_minute):
            created = client.post("/api/v1/runs", json={"objective": "Valid objective"})
            assert created.status_code == 201
        limited = client.post("/api/v1/runs", json={"objective": "Valid objective"})
        assert limited.status_code == 429
        assert limited.headers["Retry-After"] == "60"


def test_retention_purges_only_expired_rows(tmp_path) -> None:
    actor = get_current_actor()
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        rows = (
            ("old", "2020-01-01T00:00:00Z"),
            ("new", "2099-01-01T00:00:00Z"),
        )
        for run_id, created_at in rows:
            connection.execute(
                "INSERT INTO research_runs (id, workspace_id, created_by_user_id, objective, "
                "status, depth, output_format, constraints_json, created_at) "
                "VALUES (?, ?, ?, ?, 'queued', 'standard', 'technical_report', '{}', ?)",
                (run_id, actor.workspace_id, actor.user_id, run_id, created_at),
            )
        deleted = purge_expired_data(connection, retention_days=30)
        remaining = {
            row[0] for row in connection.execute("SELECT id FROM research_runs").fetchall()
        }

    assert deleted["runs"] == 1
    assert remaining == {"new"}
