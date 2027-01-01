"""Shared test fixtures."""

import pytest

from app.core.limits import rate_limiter


@pytest.fixture(autouse=True)
def reset_rate_limiter() -> None:
    rate_limiter._hits.clear()
