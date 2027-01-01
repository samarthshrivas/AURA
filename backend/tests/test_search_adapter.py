"""Tests for the search adapter and source persistence."""

from app.core.database import connect
from app.core.security import Actor
from app.providers.base import SearchProvider, SearchResult
from app.repositories import runs as run_repo
from app.repositories import sources as source_repo
from app.repositories.migrations import apply_migrations
from app.schemas.runs import CreateRunRequest
from app.tools.search import SearchAdapter, normalize_url


class FakeSearchProvider(SearchProvider):
    def __init__(self, results: list[SearchResult]) -> None:
        self._results = results

    def search(self, query: str, *, max_results: int = 5) -> list[SearchResult]:
        return self._results[:max_results]


def test_normalize_url_strips_tracking_fragment_and_slash() -> None:
    assert (
        normalize_url("HTTPS://Example.ORG/Research/?utm_source=x&q=llm#section")
        == "https://example.org/Research?q=llm"
    )


def test_search_adapter_persists_and_deduplicates(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    results = [
        SearchResult("Title A", "https://example.org/a?utm_source=x", "Snippet A"),
        SearchResult("Title A", "https://example.org/a", "Snippet A"),
        SearchResult("Title B", "https://example.org/b", "Snippet B"),
    ]
    adapter = SearchAdapter(FakeSearchProvider(results))
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Valid objective")
        )
        first = adapter.collect(connection, run.id, "objective", max_results=5)
        second = adapter.collect(connection, run.id, "objective", max_results=5)
        stored = source_repo.list_sources(connection, run.id, actor)

    assert len(first) == 2
    assert second == []
    assert len(stored) == 2
    assert {item.canonical_url for item in stored} == {
        "https://example.org/a",
        "https://example.org/b",
    }
    assert all(item.domain == "example.org" for item in stored)
    assert all(item.content_hash for item in stored)


def test_search_adapter_respects_max_results(tmp_path) -> None:
    actor = Actor(user_id="u1", workspace_id="w1")
    results = [
        SearchResult("A", "https://example.org/a", "A"),
        SearchResult("B", "https://example.org/b", "B"),
    ]
    adapter = SearchAdapter(FakeSearchProvider(results))
    with connect(f"sqlite:///{tmp_path / 'aura.db'}") as connection:
        apply_migrations(connection)
        run_repo.ensure_actor(connection, actor)
        run = run_repo.insert_run(
            connection, "run-1", actor, CreateRunRequest(objective="Valid objective")
        )
        added = adapter.collect(connection, run.id, "objective", max_results=1)

    assert len(added) == 1
