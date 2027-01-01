"""Tests for structured logging, redaction, and trace correlation."""

import json
import logging

from fastapi.testclient import TestClient

from app.core.logging import JsonFormatter, bind_context, redact_secrets, trace_id_var
from app.main import app


def test_redact_secrets_removes_keys_and_tokens() -> None:
    text = "key=nvapi-abc123XYZ Bearer secret-token api_key=supersecret"
    cleaned = redact_secrets(text)
    assert "nvapi-abc123XYZ" not in cleaned
    assert "secret-token" not in cleaned
    assert "supersecret" not in cleaned
    assert cleaned.count("[REDACTED]") == 3


def test_json_formatter_includes_trace_and_run_ids() -> None:
    with bind_context(trace_id="trace-1", run_id="run-1"):
        record = logging.LogRecord(
            "aura.test", logging.INFO, __file__, 1, "hello %s", ("world",), None
        )
        payload = json.loads(JsonFormatter().format(record))

    assert payload["message"] == "hello world"
    assert payload["trace_id"] == "trace-1"
    assert payload["run_id"] == "run-1"
    assert trace_id_var.get() is None


def test_trace_middleware_sets_response_header() -> None:
    client = TestClient(app)
    response = client.get("/api/v1/health", headers={"X-Trace-ID": "trace-abc"})
    assert response.headers["X-Trace-ID"] == "trace-abc"

    generated = client.get("/api/v1/health")
    assert generated.headers["X-Trace-ID"]
