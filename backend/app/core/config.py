"""Application configuration and environment validation.

Settings are read from environment variables on each call so tests and local runs
can override them without process restarts. Full secret handling stays on the backend.
"""

import os
from dataclasses import dataclass

APP_NAME = "aura-backend"
APP_VERSION = "0.1.0"
DEFAULT_DATABASE_URL = "sqlite:///./data/aura.db"
VALID_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})
VALID_ENVIRONMENTS = frozenset({"dev", "test", "prod"})


class ConfigError(ValueError):
    """Raised when environment configuration is missing or invalid."""


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_version: str
    environment: str
    database_url: str
    log_level: str
    cors_origins: tuple[str, ...]
    request_timeout_seconds: int
    llm_api_key: str | None
    search_api_key: str | None


def _parse_cors_origins(raw: str) -> tuple[str, ...]:
    return tuple(origin.strip() for origin in raw.split(",") if origin.strip())


def _parse_positive_int(name: str, raw: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise ConfigError(f"{name} must be a positive integer (got {raw!r})") from exc
    if value <= 0:
        raise ConfigError(f"{name} must be a positive integer (got {value})")
    return value


def get_settings() -> Settings:
    """Load and validate settings from the environment, or raise ConfigError."""
    environment = os.environ.get("AURA_ENV", "dev").strip().lower()
    log_level = os.environ.get("LOG_LEVEL", "INFO").strip().upper()
    database_url = os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL).strip() or DEFAULT_DATABASE_URL
    timeout_raw = os.environ.get("REQUEST_TIMEOUT_SECONDS", "30").strip()
    cors_raw = os.environ.get(
        "CORS_ORIGINS", "http://127.0.0.1:3000,http://localhost:3000"
    )

    errors: list[str] = []
    if environment not in VALID_ENVIRONMENTS:
        errors.append(
            f"AURA_ENV must be one of {sorted(VALID_ENVIRONMENTS)} (got {environment!r})"
        )
    if log_level not in VALID_LOG_LEVELS:
        errors.append(
            f"LOG_LEVEL must be one of {sorted(VALID_LOG_LEVELS)} (got {log_level!r})"
        )
    if not database_url.startswith("sqlite:///"):
        errors.append("DATABASE_URL must start with 'sqlite:///' for on-demand storage")
    try:
        timeout = _parse_positive_int("REQUEST_TIMEOUT_SECONDS", timeout_raw)
    except ConfigError as exc:
        errors.append(str(exc))
        timeout = 30

    if errors:
        raise ConfigError("Invalid configuration: " + "; ".join(errors))

    return Settings(
        app_name=APP_NAME,
        app_version=APP_VERSION,
        environment=environment,
        database_url=database_url,
        log_level=log_level,
        cors_origins=_parse_cors_origins(cors_raw),
        request_timeout_seconds=timeout,
        llm_api_key=os.environ.get("LLM_API_KEY") or None,
        search_api_key=os.environ.get("SEARCH_API_KEY") or None,
    )


def get_database_url() -> str:
    """Return the validated database URL."""
    return get_settings().database_url
