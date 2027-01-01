"""Tests for citation-backed report generation and persistence."""

from app.core.database import connect
from app.core.security import Actor
from app.providers.mock_llm import MockLLMProvider
from app.repositories import artifacts as artifact_repo
from app.repositories import runs as run_repo
from app.repositories.migrations import apply_migrations
from app.schemas.evidence import EvidenceRecord
from app.schemas.report import ResearchReport
from app.schemas.runs import CreateRunRequest
from app.schemas.sources import SourceRecord
from app.services.reporting import generate_report, persist_report


def _source(source_id: str) -> SourceRecord:
    return SourceRecord(
        id=source_id,
        run_id="run-1",
        url=f"https://example.org/{source_id}",
        canonical_url=f"https://example.org/{source_id}",
        title=f"Title {source_id}",
        domain="example.org",
        retrieved_at="2027-01-01T00:00:00+00:00",
        published_at=None,
        content_hash="hash",
        metadata={"snippet": f"Snippet {source_id}"},
    )


def test_report_citations_reference_only_stored_sources() -> None:
    sources = [_source("src-1"), _source("src-2")]
    evidence = [
        EvidenceRecord(
            id="ev-1", source_id="src-1", snippet="Snippet src-1", claim_relation="supports"
        ),
        EvidenceRecord(
            id="ev-2", source_id="src-2", snippet="Snippet src-2", claim_relation="supports"
        ),
        EvidenceRecord(
            id="ev-3", source_id="unknown-src", snippet="Untrusted", claim_relation="supports"
        ),
    ]

    report = generate_report("Valid objective", sources, evidence, MockLLMProvider())

    assert isinstance(report, ResearchReport)
    assert report.source_ids == ["src-1", "src-2"]
    assert len(report.sections) == 2
    assert all(
        citation.source_id in {source.id for source in sources}
        for section in report.sections
        for citation in section.citations
    )


def test_report_persists_and_is_actor_scoped(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    other = Actor(user_id="u2", workspace_id="w2")
    sources = [_source("src-1")]
    evidence = [
        EvidenceRecord(
            id="ev-1", source_id="src-1", snippet="Snippet src-1", claim_relation="supports"
        )
    ]
    report = generate_report("Valid objective", sources, evidence, MockLLMProvider())

    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Valid objective")
        )
        artifact_id = persist_report(connection, run.id, report)
        loaded = artifact_repo.get_report_artifact(connection, run.id, actor)
        denied = artifact_repo.get_report_artifact(connection, run.id, other)
        created_at = artifact_repo.get_report_created_at(connection, run.id, actor)

    assert artifact_id
    assert loaded == report
    assert denied is None
    assert created_at is not None
