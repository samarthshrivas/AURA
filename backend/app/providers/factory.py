"""Provider selection. Real adapters are added once providers are chosen."""

from app.providers.base import LLMProvider, SearchProvider
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider


def get_llm_provider() -> LLMProvider:
    return MockLLMProvider()


def get_search_provider() -> SearchProvider:
    return MockSearchProvider()
