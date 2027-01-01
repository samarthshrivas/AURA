"""Provider selection. Real adapters are added once providers are chosen."""

from app.core.config import get_settings
from app.providers.base import LLMProvider, SearchProvider
from app.providers.mock_llm import MockLLMProvider
from app.providers.mock_search import MockSearchProvider
from app.providers.nvidia import NVIDIALLMProvider


def get_llm_provider() -> LLMProvider:
    settings = get_settings()
    if settings.llm_provider == "nvidia":
        return NVIDIALLMProvider(
            api_key=settings.nvidia_api_key or "",
            model=settings.nvidia_model,
        )
    return MockLLMProvider()


def get_search_provider() -> SearchProvider:
    return MockSearchProvider()
