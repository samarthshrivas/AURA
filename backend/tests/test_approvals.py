"""Tests for persisted human approvals and server-side enforcement."""

import pytest
from fastapi.testclient import TestClient

from app.core.database import connect
from app.core.security import Actor
from app.main import app
from app.repositories import approvals as approval_repo
from app.services.approval_enforcement import execute_with_approval, verify_approval
from app.tools.registry import ToolAction, ToolPermissionError, ToolRegistry, ToolSpec


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")
    with TestClient(app) as test_client:
        yield test_client


def _registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(ToolSpec("read_doc", ToolAction.READ, "Read"), lambda text: text)
    registry.register(
        ToolSpec("send_email", ToolAction.WRITE_CONSEQUENTIAL, "Send"), lambda **_kwargs: "sent"
    )
    return registry


def test_write_tool_denied_without_approval(client) -> None:
    client.post("/api/v1/runs", json={"objective": "Valid objective"})
    actor = Actor(
        user_id="00000000-0000-4000-8000-000000000001",
        workspace_id="00000000-0000-4000-8000-000000000002",
    )
    with connect() as connection:
        with pytest.raises(ToolPermissionError, match="approval"):
            execute_with_approval(connection, _registry(), "send_email", {}, actor)
        read_result = execute_with_approval(
            connection, _registry(), "read_doc", {"text": "ok"}, actor
        )
        assert read_result == "ok"


def test_approval_api_and_execution(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    actor = Actor(
        user_id="00000000-0000-4000-8000-000000000001",
        workspace_id="00000000-0000-4000-8000-000000000002",
    )
    with connect() as connection:
        approval = approval_repo.create_approval(
            connection, run_id, actor, "send_email", "send_email", {"to": "a@example.org"}
        )

    assert client.get(f"/api/v1/approvals/{approval.id}").json()["status"] == "pending"
    approved = client.post(f"/api/v1/approvals/{approval.id}/approve")
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"

    with connect() as connection:
        assert (
            execute_with_approval(
                connection,
                _registry(),
                "send_email",
                {"to": "a@example.org"},
                actor,
                approval.id,
            )
            == "sent"
        )
        with pytest.raises(ToolPermissionError, match="does not match"):
            execute_with_approval(
                connection,
                _registry(),
                "send_email",
                {"to": "evil@example.org"},
                actor,
                approval.id,
            )


def test_modified_arguments_invalidate_approval(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    actor = Actor(
        user_id="00000000-0000-4000-8000-000000000001",
        workspace_id="00000000-0000-4000-8000-000000000002",
    )
    with connect() as connection:
        approval = approval_repo.create_approval(
            connection, run_id, actor, "send_email", "send_email", {"to": "a@example.org"}
        )
        client.post(f"/api/v1/approvals/{approval.id}/approve")
        with pytest.raises(ToolPermissionError, match="does not match"):
            verify_approval(
                connection, approval.id, actor, "send_email", "send_email", {"to": "b@example.org"}
            )


def test_expired_approval_denied(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    actor = Actor(
        user_id="00000000-0000-4000-8000-000000000001",
        workspace_id="00000000-0000-4000-8000-000000000002",
    )
    with connect() as connection:
        approval = approval_repo.create_approval(
            connection, run_id, actor, "send_email", "send_email", {}
        )
        client.post(f"/api/v1/approvals/{approval.id}/approve")
        connection.execute(
            "UPDATE approvals SET expires_at = '2020-01-01T00:00:00Z' WHERE id = ?",
            (approval.id,),
        )
        with pytest.raises(ToolPermissionError, match="expired"):
            verify_approval(connection, approval.id, actor, "send_email", "send_email", {})


def test_cross_user_approval_denied(client, monkeypatch) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    actor = Actor(
        user_id="00000000-0000-4000-8000-000000000001",
        workspace_id="00000000-0000-4000-8000-000000000002",
    )
    with connect() as connection:
        approval = approval_repo.create_approval(
            connection, run_id, actor, "send_email", "send_email", {}
        )
    monkeypatch.setenv("AURA_DEV_USER_ID", "33333333-3333-4333-8333-333333333333")
    assert client.get(f"/api/v1/approvals/{approval.id}").status_code == 404
    assert client.post(f"/api/v1/approvals/{approval.id}/approve").status_code == 404
