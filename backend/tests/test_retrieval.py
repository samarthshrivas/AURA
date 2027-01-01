"""Tests for chunking, indexing, and actor-scoped FTS5 retrieval."""

from app.core.database import connect
from app.core.security import Actor
from app.repositories import documents as document_repo
from app.repositories import runs as run_repo
from app.repositories.migrations import apply_migrations
from app.services.chunking import chunk_text, index_document
from app.services.parsing import ParsedDocument
from app.services.retrieval import build_fts_query, search_chunks


def test_chunk_text_overlaps_and_bounds() -> None:
    words = " ".join(f"w{i}" for i in range(10))
    chunks = chunk_text(words, chunk_size=4, overlap=1)
    assert chunks[0] == "w0 w1 w2 w3"
    assert chunks[1].startswith("w3 ")
    assert chunk_text("   ", chunk_size=4, overlap=1) == []


def test_index_and_retrieve_retains_metadata_and_ownership(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    other = Actor(user_id="u2", workspace_id="w2")
    parsed = ParsedDocument(
        text="# Intro\nQuantum computing overview\n# Methods\nBenchmark methodology",
        pages=[(1, "Quantum computing overview")],
        sections=[("Intro", "Quantum computing overview"), ("Methods", "Benchmark methodology")],
    )
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        doc_id = document_repo.insert_document(
            connection, actor, "paper.md", "text/markdown", 100, "db://documents/.md"
        )
        count = index_document(connection, doc_id, parsed)
        matches = search_chunks(connection, "Quantum computing", actor)
        denied = search_chunks(connection, "Quantum computing", other)

    assert count == 2
    assert len(matches) == 1
    assert matches[0].document_id == doc_id
    assert matches[0].filename == "paper.md"
    assert matches[0].section == "Intro"
    assert matches[0].page == 1
    assert denied == []


def test_fts_query_sanitizes_special_characters() -> None:
    assert build_fts_query('"quantum": (computing) OR AI') == "quantum OR computing OR AI"
    assert build_fts_query("   ") == ""
