"""Tests for evidence persistence."""

from app.core.database import connect
from app.core.security import Actor
from app.repositories import evidence as evidence_repo
from app.repositories import runs as run_repo
from app.repositories import sources as source_repo
from app.repositories.migrations import apply_migrations
from app.schemas.runs import CreateRunRequest
from app.schemas.sources import SourceRecord
from app.services.evidence import store_evidence_from_sources


def _source(source_id: str, run_id: str, snippet: str) -> SourceRecord:
    return SourceRecord(
        id=source_id,
        run_id=run_id,
        url="https://example.org/a",
        canonical_url="https://example.org/a",
        title="Title",
        domain="example.org",
        retrieved_at="2027-01-01T00:00:00+00:00",
        published_at=None,
        content_hash="hash",
        metadata={"snippet": snippet},
    )


def test_evidence_is_persisted_and_deduplicated(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Valid objective")
        )
        source_repo.insert_source(
            connection,
            source_id="src-1",
            run_id=run.id,
            url="https://example.org/a",
            canonical_url="https://example.org/a",
            title="Title",
            domain="example.org",
            retrieved_at="2027-01-01T00:00:00Z",
            published_at=None,
            content_hash="hash",
            metadata={"snippet": "Evidence snippet"},
        )
        sources = [_source("src-1", run.id, "Evidence snippet")]
        first = store_evidence_from_sources(connection, sources)
        second = store_evidence_from_sources(connection, sources)
        stored = evidence_repo.list_evidence_for_run(connection, run.id, actor)

    assert len(first) == 1
    assert second == []
    assert len(stored) == 1
    assert stored[0].snippet == "Evidence snippet"
    assert stored[0].location_hint == "https://example.org/a"
    assert stored[0].claim_relation == "supports"


def test_evidence_listing_is_actor_scoped(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    other = Actor(user_id="u2", workspace_id="w2")
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Valid objective")
        )
        source_repo.insert_source(
            connection,
            source_id="src-1",
            run_id=run.id,
            url="https://example.org/a",
            canonical_url="https://example.org/a",
            title="Title",
            domain="example.org",
            retrieved_at="2027-01-01T00:00:00Z",
            published_at=None,
            content_hash="hash",
            metadata={"snippet": "Evidence snippet"},
        )
        store_evidence_from_sources(connection, [_source("src-1", run.id, "Evidence snippet")])
        assert len(evidence_repo.list_evidence_for_run(connection, run.id, actor)) == 1
        assert evidence_repo.list_evidence_for_run(connection, run.id, other) == []
