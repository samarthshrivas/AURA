"""Tests for report and sources API endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.core.database import connect
from app.core.security import Actor
from app.main import app
from app.repositories import artifacts as artifact_repo
from app.repositories import evidence as evidence_repo
from app.repositories import runs as run_repo
from app.repositories import sources as source_repo
from app.schemas.report import Citation, ReportSection, ResearchReport


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")
    with TestClient(app) as test_client:
        yield test_client


def _seed_run(client) -> str:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    actor = Actor(
        user_id="00000000-0000-4000-8000-000000000001",
        workspace_id="00000000-0000-4000-8000-000000000002",
    )
    report = ResearchReport(
        objective="Valid objective",
        summary="Summary",
        sections=[
            ReportSection(
                title="Source 1",
                body="Finding",
                citations=[Citation(source_id="src-1", claim="Finding", snippet="Snippet")],
            )
        ],
        source_ids=["src-1"],
    )
    with connect() as connection:
        source_repo.insert_source(
            connection,
            source_id="src-1",
            run_id=run_id,
            url="https://example.org/a",
            canonical_url="https://example.org/a",
            title="Source 1",
            domain="example.org",
            retrieved_at="2027-01-01T00:00:00Z",
            published_at=None,
            content_hash="hash",
            metadata={"snippet": "Snippet"},
        )
        evidence_repo.insert_evidence(
            connection, "ev-1", "src-1", "Snippet", "https://example.org/a", "supports"
        )
        artifact_repo.insert_artifact(
            connection, "art-1", run_id, "report", report.model_dump_json(), "application/json"
        )
    assert run_repo.get_run(connection, run_id, actor) is not None
    return run_id


def test_report_endpoint_returns_citation_backed_report(client) -> None:
    run_id = _seed_run(client)
    response = client.get(f"/api/v1/runs/{run_id}/report")

    assert response.status_code == 200
    body = response.json()
    assert body["source_ids"] == ["src-1"]
    assert body["sections"][0]["citations"][0]["source_id"] == "src-1"


def test_sources_endpoint_returns_sources_and_evidence(client) -> None:
    run_id = _seed_run(client)
    response = client.get(f"/api/v1/runs/{run_id}/sources")

    assert response.status_code == 200
    body = response.json()
    assert len(body["sources"]) == 1
    assert body["sources"][0]["canonical_url"] == "https://example.org/a"
    assert body["evidence"][0]["source_id"] == "src-1"


def test_report_and_sources_404_for_unknown_run(client) -> None:
    assert client.get("/api/v1/runs/missing/report").status_code == 404
    assert client.get("/api/v1/runs/missing/sources").status_code == 404


def test_report_404_when_not_generated(client) -> None:
    run_id = client.post("/api/v1/runs", json={"objective": "Valid objective"}).json()["id"]
    assert client.get(f"/api/v1/runs/{run_id}/report").status_code == 404
