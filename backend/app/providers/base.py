"""Typed provider contracts and result models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class SearchResult:
    title: str
    url: str
    snippet: str
    published_at: str | None = None


@dataclass(frozen=True)
class LLMResponse:
    text: str
    model: str


class LLMProvider(ABC):
    """Generate text from a prompt without exposing provider-specific details."""

    @abstractmethod
    def generate(self, prompt: str, *, max_tokens: int = 1000) -> LLMResponse:
        raise NotImplementedError


class SearchProvider(ABC):
    """Return normalized, bounded search results for a query."""

    @abstractmethod
    def search(self, query: str, *, max_results: int = 5) -> list[SearchResult]:
        raise NotImplementedError
