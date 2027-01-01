"""Deterministic mock LLM provider for tests and local runs."""

import hashlib

from app.providers.base import LLMProvider, LLMResponse


class MockLLMProvider(LLMProvider):
    """Return stable, prompt-derived text without external calls or credentials."""

    def __init__(self, responses: dict[str, str] | None = None) -> None:
        self._responses = responses or {}

    def generate(self, prompt: str, *, max_tokens: int = 1000) -> LLMResponse:
        if max_tokens <= 0:
            raise ValueError("max_tokens must be positive")
        if prompt in self._responses:
            text = self._responses[prompt]
        else:
            digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:8]
            text = f"[mock-llm:{digest}] Deterministic response for: {prompt.strip()[:200]}"
        return LLMResponse(text=text[:max_tokens], model="mock-llm-v1")
