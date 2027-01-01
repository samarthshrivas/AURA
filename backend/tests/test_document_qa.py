"""Tests for document-grounded Q&A and file/page citations."""

import pytest
from fastapi.testclient import TestClient

from app.core.database import connect
from app.core.security import Actor
from app.main import app
from app.providers.mock_llm import MockLLMProvider
from app.repositories import documents as document_repo
from app.repositories import runs as run_repo
from app.repositories.migrations import apply_migrations
from app.services.chunking import index_document
from app.services.document_qa import answer_from_documents
from app.services.parsing import ParsedDocument


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")
    with TestClient(app) as test_client:
        yield test_client


def _seed(tmp_path, actor: Actor) -> str:
    parsed = ParsedDocument(
        text="Quantum error correction overview",
        pages=[(1, "Quantum error correction overview")],
        sections=[("Intro", "Quantum error correction overview")],
    )
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        doc_id = document_repo.insert_document(
            connection, actor, "paper.md", "text/markdown", 100, "db://documents/.md"
        )
        index_document(connection, doc_id, parsed)
    return doc_id


def test_answer_cites_file_page_and_section(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    doc_id = _seed(tmp_path, actor)
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        answer = answer_from_documents(
            connection, "Quantum error correction", actor, MockLLMProvider()
        )

    assert answer.answer
    assert len(answer.citations) == 1
    citation = answer.citations[0]
    assert citation.document_id == doc_id
    assert citation.filename == "paper.md"
    assert citation.page == 1
    assert citation.section == "Intro"


def test_qa_endpoint_and_ownership(client, tmp_path, monkeypatch) -> None:
    actor = Actor(
        user_id="00000000-0000-4000-8000-000000000001",
        workspace_id="00000000-0000-4000-8000-000000000002",
    )
    _seed(tmp_path, actor)
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")

    response = client.post("/api/v1/documents/qa", json={"question": "Quantum error correction"})
    assert response.status_code == 200
    assert response.json()["citations"][0]["filename"] == "paper.md"

    monkeypatch.setenv("AURA_DEV_USER_ID", "55555555-5555-4555-8555-555555555555")
    denied = client.post("/api/v1/documents/qa", json={"question": "Quantum error correction"})
    assert denied.json()["citations"] == []


def test_no_matching_evidence_returns_empty_citations(client) -> None:
    response = client.post("/api/v1/documents/qa", json={"question": "Unrelated topic"})
    assert response.status_code == 200
    assert response.json()["citations"] == []
