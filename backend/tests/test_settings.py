"""Tests for environment validation."""

import pytest

from app.core.config import ConfigError, get_settings


def test_defaults_are_valid(monkeypatch) -> None:
    for key in (
        "AURA_ENV",
        "LOG_LEVEL",
        "DATABASE_URL",
        "REQUEST_TIMEOUT_SECONDS",
        "CORS_ORIGINS",
        "LLM_API_KEY",
        "SEARCH_API_KEY",
    ):
        monkeypatch.delenv(key, raising=False)

    settings = get_settings()

    assert settings.environment == "dev"
    assert settings.log_level == "INFO"
    assert settings.database_url == "sqlite:///./data/aura.db"
    assert settings.request_timeout_seconds == 30
    assert settings.cors_origins == ("http://127.0.0.1:3000", "http://localhost:3000")
    assert settings.llm_api_key is None
    assert settings.search_api_key is None


def test_env_overrides_are_applied(monkeypatch) -> None:
    monkeypatch.setenv("AURA_ENV", "test")
    monkeypatch.setenv("LOG_LEVEL", "debug")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./data/test.db")
    monkeypatch.setenv("REQUEST_TIMEOUT_SECONDS", "12")
    monkeypatch.setenv("CORS_ORIGINS", "http://example.com, http://a.example.com")
    monkeypatch.setenv("LLM_API_KEY", "test-key")

    settings = get_settings()

    assert settings.environment == "test"
    assert settings.log_level == "DEBUG"
    assert settings.database_url == "sqlite:///./data/test.db"
    assert settings.request_timeout_seconds == 12
    assert settings.cors_origins == ("http://example.com", "http://a.example.com")
    assert settings.llm_api_key == "test-key"


def test_invalid_database_url_reports_clear_error(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/aura")

    with pytest.raises(ConfigError, match="DATABASE_URL must start with 'sqlite:///'"):
        get_settings()


def test_multiple_invalid_values_are_reported_together(monkeypatch) -> None:
    monkeypatch.setenv("AURA_ENV", "staging")
    monkeypatch.setenv("LOG_LEVEL", "VERBOSE")
    monkeypatch.setenv("REQUEST_TIMEOUT_SECONDS", "0")

    with pytest.raises(ConfigError) as exc_info:
        get_settings()

    message = str(exc_info.value)
    assert "AURA_ENV" in message
    assert "LOG_LEVEL" in message
    assert "REQUEST_TIMEOUT_SECONDS" in message


def test_non_integer_timeout_reports_clear_error(monkeypatch) -> None:
    monkeypatch.setenv("REQUEST_TIMEOUT_SECONDS", "abc")

    with pytest.raises(ConfigError, match="positive integer"):
        get_settings()
