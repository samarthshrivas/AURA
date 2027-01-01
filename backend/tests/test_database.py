"""Tests for on-demand SQLite database access and readiness."""

import pytest
from fastapi.testclient import TestClient

from app.core import database
from app.main import app

client = TestClient(app)


def test_resolve_sqlite_path_returns_relative_path() -> None:
    assert database.resolve_sqlite_path("sqlite:///./data/aura.db") == "./data/aura.db"


def test_resolve_sqlite_path_returns_none_for_memory() -> None:
    assert database.resolve_sqlite_path("sqlite:///:memory:") is None
    assert database.resolve_sqlite_path("sqlite:///") is None


def test_resolve_sqlite_path_rejects_other_urls() -> None:
    with pytest.raises(ValueError, match="sqlite:///"):
        database.resolve_sqlite_path("postgresql://localhost/aura")


def test_connect_creates_database_on_demand(tmp_path, monkeypatch) -> None:
    db_file = tmp_path / "nested" / "aura.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file.as_posix()}")

    with database.connect() as connection:
        connection.execute("CREATE TABLE probe (id INTEGER PRIMARY KEY)")

    assert db_file.exists()


def test_check_health_returns_true_for_valid_sqlite(tmp_path) -> None:
    db_file = tmp_path / "aura.db"
    assert database.check_health(f"sqlite:///{db_file.as_posix()}") is True


def test_check_health_returns_false_for_invalid_url() -> None:
    assert database.check_health("postgresql://localhost/aura") is False


def test_readiness_endpoint_ok(tmp_path, monkeypatch) -> None:
    db_file = tmp_path / "aura.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file.as_posix()}")

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_readiness_endpoint_returns_503_when_db_unavailable(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/aura")

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
