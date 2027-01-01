"""Deterministic mock search provider with a small local corpus."""

from app.providers.base import SearchProvider, SearchResult

CORPUS: tuple[SearchResult, ...] = (
    SearchResult(
        title="Open-source LLM landscape overview",
        url="https://example.org/research/open-source-llms",
        snippet="Survey of open-source language models under 10B parameters and their tradeoffs.",
        published_at="2026-05-01",
    ),
    SearchResult(
        title="Benchmarking compact language models",
        url="https://example.org/research/compact-benchmarks",
        snippet="Reproducible evaluation of compact models across reasoning and summarization.",
        published_at="2026-06-15",
    ),
    SearchResult(
        title="Source-backed research workflows",
        url="https://example.org/research/evidence-workflows",
        snippet="Design patterns for collecting evidence and validating citations in reports.",
        published_at="2026-07-20",
    ),
)


class MockSearchProvider(SearchProvider):
    """Return deterministic, deduplicated results from a fixed corpus."""

    def __init__(self, corpus: tuple[SearchResult, ...] = CORPUS) -> None:
        self._corpus = corpus

    def search(self, query: str, *, max_results: int = 5) -> list[SearchResult]:
        if max_results <= 0:
            raise ValueError("max_results must be positive")
        terms = {term for term in query.lower().split() if len(term) > 2}
        seen: set[str] = set()
        results: list[SearchResult] = []
        for item in self._corpus:
            if item.url in seen:
                continue
            haystack = f"{item.title} {item.snippet}".lower()
            if not terms or any(term in haystack for term in terms):
                seen.add(item.url)
                results.append(item)
                if len(results) >= max_results:
                    break
        return results
