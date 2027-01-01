"""Tests for the NVIDIA provider adapter and factory selection."""

import json
import urllib.error

import pytest

from app.providers.base import LLMProvider
from app.providers.factory import get_llm_provider
from app.providers.mock_llm import MockLLMProvider
from app.providers.nvidia import NVIDIALLMProvider, NVIDIAProviderError


class _FakeResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *_args: object) -> None:
        return None


def test_nvidia_provider_sends_expected_request(monkeypatch) -> None:
    captured: dict[str, object] = {}

    def fake_urlopen(request, timeout):  # type: ignore[no-untyped-def]
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["body"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        return _FakeResponse({"choices": [{"message": {"content": "Verified answer"}}]})

    monkeypatch.setattr("app.providers.nvidia.urllib.request.urlopen", fake_urlopen)
    provider = NVIDIALLMProvider("test-key", "nvidia/test-model")

    response = provider.generate("Summarize evidence", max_tokens=50)

    assert response.text == "Verified answer"
    assert response.model == "nvidia/test-model"
    assert captured["url"] == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-key"
    assert captured["body"]["model"] == "nvidia/test-model"
    assert captured["body"]["max_tokens"] == 50


def test_nvidia_provider_handles_http_error(monkeypatch) -> None:
    def fake_urlopen(_request, *, timeout):  # type: ignore[no-untyped-def]
        raise urllib.error.HTTPError("https://x", 401, "Unauthorized", {}, None)

    monkeypatch.setattr("app.providers.nvidia.urllib.request.urlopen", fake_urlopen)
    with pytest.raises(NVIDIAProviderError, match="401"):
        NVIDIALLMProvider("bad-key", "nvidia/test-model").generate("hello")


def test_nvidia_provider_rejects_empty_credentials() -> None:
    with pytest.raises(ValueError, match="NVIDIA_API_KEY"):
        NVIDIALLMProvider("", "nvidia/test-model")


def test_factory_selects_nvidia_when_configured(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "nvidia")
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")
    monkeypatch.setenv("NVIDIA_MODEL", "nvidia/test-model")
    monkeypatch.setattr(
        "app.providers.nvidia.urllib.request.urlopen",
        lambda _request, *, timeout: _FakeResponse({"choices": [{"message": {"content": "ok"}}]}),
    )

    provider = get_llm_provider()
    assert isinstance(provider, LLMProvider)
    assert not isinstance(provider, MockLLMProvider)
    assert provider.generate("hello").model == "nvidia/test-model"


def test_factory_defaults_to_mock(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    assert isinstance(get_llm_provider(), MockLLMProvider)
