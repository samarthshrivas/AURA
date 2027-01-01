"""NVIDIA NIM LLM provider adapter (OpenAI-compatible chat completions)."""

import json
import os
import urllib.error
import urllib.request

from app.providers.base import LLMProvider, LLMResponse

DEFAULT_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_TIMEOUT_SECONDS = 30.0


class NVIDIAProviderError(RuntimeError):
    """Raised when the NVIDIA API request fails."""


class NVIDIALLMProvider(LLMProvider):
    """Call a configured NVIDIA NIM model using stdlib HTTP (no extra deps)."""

    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        if not api_key:
            raise ValueError("NVIDIA_API_KEY is required")
        if not model:
            raise ValueError("NVIDIA model is required")
        self._api_key = api_key
        self._model = model
        self._base_url = base_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    def generate(self, prompt: str, *, max_tokens: int = 1000) -> LLMResponse:
        if max_tokens <= 0:
            raise ValueError("max_tokens must be positive")
        body = json.dumps(
            {
                "model": self._model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": 0.2,
                "stream": False,
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self._base_url}/chat/completions",
            data=body,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise NVIDIAProviderError(f"NVIDIA API returned HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise NVIDIAProviderError("NVIDIA API request failed or timed out") from exc

        try:
            text = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise NVIDIAProviderError("NVIDIA API returned an unexpected response") from exc
        return LLMResponse(text=str(text), model=self._model)


def provider_from_env() -> NVIDIALLMProvider:
    """Build the NVIDIA provider from environment variables."""
    return NVIDIALLMProvider(
        api_key=os.environ.get("NVIDIA_API_KEY", ""),
        model=os.environ.get("NVIDIA_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b"),
    )
