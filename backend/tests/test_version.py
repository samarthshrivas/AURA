"""Tests for version endpoint and CORS policy."""

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app

client = TestClient(app)


def test_version_endpoint_returns_json() -> None:
    response = client.get("/api/v1/version")

    assert response.status_code == 200
    assert response.json() == {"service": "aura-backend", "version": "0.1.0"}


def test_cors_allows_configured_origin() -> None:
    origin = get_settings().cors_origins[0]

    response = client.get("/api/v1/health", headers={"Origin": origin})

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin


def test_cors_rejects_unconfigured_origin() -> None:
    response = client.get("/api/v1/health", headers={"Origin": "https://evil.example"})

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
