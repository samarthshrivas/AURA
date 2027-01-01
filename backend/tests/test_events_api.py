"""Tests for persisted SSE events and reconnect replay."""

import json

import pytest
from fastapi.testclient import TestClient

from app.core.database import connect
from app.core.security import get_current_actor
from app.domain.enums import EventType, RunStatus
from app.main import app
from app.repositories import events as event_repo
from app.repositories import runs as run_repo


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")
    with TestClient(app) as test_client:
        yield test_client


def parse_frames(body: str) -> list[dict[str, object]]:
    frames = []
    for block in body.strip().split("\n\n"):
        if not block.strip():
            continue
        frame: dict[str, object] = {}
        for line in block.splitlines():
            key, _, value = line.partition(": ")
            frame[key] = value
        frames.append(frame)
    return frames


def test_create_run_emits_initial_status_event(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    with connect() as connection:
        events = event_repo.list_events(connection, run_id)

    assert len(events) == 1
    assert events[0].event_type == EventType.RUN_STATUS
    assert events[0].payload == {"status": "queued"}


def test_sse_stream_replays_missed_events(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    with connect() as connection:
        event_repo.append_event(connection, run_id, EventType.PLAN_CREATED, {"steps": 3})
        event_repo.append_event(connection, run_id, EventType.STEP_COMPLETED, {"step": "search"})
        run_repo.update_run_status(connection, run_id, get_current_actor(), RunStatus.COMPLETED)

    response = client.get(f"/api/v1/runs/{run_id}/events", headers={"Last-Event-ID": "1"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")

    frames = parse_frames(response.text)
    assert [frame["id"] for frame in frames] == ["2", "3"]
    assert frames[0]["event"] == "plan.created"
    assert json.loads(str(frames[1]["data"]))["payload"] == {"step": "search"}


def test_sse_stream_uses_after_query_param(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    with connect() as connection:
        event_repo.append_event(connection, run_id, EventType.PLAN_CREATED, {"steps": 2})
        run_repo.update_run_status(connection, run_id, get_current_actor(), RunStatus.CANCELLED)

    response = client.get(f"/api/v1/runs/{run_id}/events?after=1")
    frames = parse_frames(response.text)
    assert [frame["id"] for frame in frames] == ["2"]


def test_sse_unknown_run_returns_404(client) -> None:
    assert client.get("/api/v1/runs/missing/events").status_code == 404


def test_sse_cross_user_denied(client, monkeypatch) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    monkeypatch.setenv("AURA_DEV_USER_ID", "22222222-2222-4222-8222-222222222222")
    assert client.get(f"/api/v1/runs/{run_id}/events").status_code == 404
