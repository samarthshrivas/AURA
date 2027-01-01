"""Tests for provider contracts and deterministic mocks."""

import pytest

from app.providers.base import LLMProvider, SearchProvider
from app.providers.factory import get_llm_provider, get_search_provider
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider


def test_factory_returns_provider_contracts() -> None:
    assert isinstance(get_llm_provider(), LLMProvider)
    assert isinstance(get_search_provider(), SearchProvider)


def test_mock_llm_is_deterministic() -> None:
    provider = MockLLMProvider()
    first = provider.generate("Compare compact models")
    second = provider.generate("Compare compact models")

    assert first == second
    assert first.model == "mock-llm-v1"
    assert first.text


def test_mock_llm_honors_custom_responses_and_max_tokens() -> None:
    provider = MockLLMProvider({"hello": "hello world"})
    assert provider.generate("hello", max_tokens=5).text == "hello"
    with pytest.raises(ValueError, match="positive"):
        provider.generate("hello", max_tokens=0)


def test_mock_search_is_deterministic_and_bounded() -> None:
    provider = MockSearchProvider()
    first = provider.search("models", max_results=2)
    second = provider.search("models", max_results=2)

    assert first == second
    assert len(first) == 2
    assert len({result.url for result in first}) == 2


def test_mock_search_handles_empty_query_and_limit() -> None:
    provider = MockSearchProvider()
    assert provider.search("   ", max_results=1)[0].url.startswith("https://")
    with pytest.raises(ValueError, match="positive"):
        provider.search("anything", max_results=0)
    with pytest.raises(ValueError, match="positive"):
        provider.search("anything", max_results=-1)
