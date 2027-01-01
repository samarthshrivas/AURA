"""Application configuration from environment variables.

Full env validation is introduced in AURA-003.
"""

import os

APP_NAME = "aura-backend"
APP_VERSION = "0.1.0"
DEFAULT_DATABASE_URL = "sqlite:///./data/aura.db"


def get_database_url() -> str:
    """Return the configured database URL, defaulting to on-demand SQLite."""
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL).strip() or DEFAULT_DATABASE_URL
