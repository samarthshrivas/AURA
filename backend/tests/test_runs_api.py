"""Integration tests for the research run API."""

import pytest
from fastapi.testclient import TestClient

from app.core.database import connect
from app.core.security import get_current_actor
from app.domain.enums import RunStatus
from app.main import app
from app.repositories import runs as run_repo


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")
    with TestClient(app) as test_client:
        yield test_client


def test_create_get_and_list_run(client) -> None:
    created = client.post("/api/v1/runs", json={"objective": "Compare open-source LLMs"})
    assert created.status_code == 201
    run_id = created.json()["id"]
    assert created.json()["status"] == "queued"

    detail = client.get(f"/api/v1/runs/{run_id}")
    assert detail.status_code == 200
    assert detail.json()["objective"] == "Compare open-source LLMs"
    assert detail.json()["constraints"]["max_steps"] == 20

    listed = client.get("/api/v1/runs")
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert listed.json()["items"][0]["id"] == run_id


def test_invalid_objective_rejected(client) -> None:
    assert client.post("/api/v1/runs", json={"objective": "  "}).status_code == 422
    assert client.post("/api/v1/runs", json={"objective": "ab"}).status_code == 422


def test_invalid_constraints_rejected(client) -> None:
    response = client.post(
        "/api/v1/runs",
        json={"objective": "Valid objective", "constraints": {"max_steps": 0}},
    )
    assert response.status_code == 422


def test_cancel_run(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]

    cancelled = client.post(f"/api/v1/runs/{run_id}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json() == {"id": run_id, "status": "cancelled"}

    # Cancellation is idempotent for an already-cancelled run.
    repeat = client.post(f"/api/v1/runs/{run_id}/cancel")
    assert repeat.status_code == 200
    assert repeat.json()["status"] == "cancelled"


def test_cancel_completed_run_returns_409(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    with connect() as connection:
        run_repo.update_run_status(connection, run_id, get_current_actor(), RunStatus.COMPLETED)

    assert client.post(f"/api/v1/runs/{run_id}/cancel").status_code == 409


def test_unknown_run_returns_404(client) -> None:
    assert client.get("/api/v1/runs/does-not-exist").status_code == 404
    assert client.post("/api/v1/runs/does-not-exist/cancel").status_code == 404


def test_cross_user_run_access_denied(client, monkeypatch) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]

    monkeypatch.setenv("AURA_DEV_USER_ID", "11111111-1111-4111-8111-111111111111")
    assert client.get(f"/api/v1/runs/{run_id}").status_code == 404
    assert client.post(f"/api/v1/runs/{run_id}/cancel").status_code == 404
    assert client.get("/api/v1/runs").json()["total"] == 0
