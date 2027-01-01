"""Server-side rate limits and quotas."""

import time
from collections import defaultdict, deque
from dataclasses import dataclass

from fastapi import HTTPException, Request

from app.core.security import Actor

MAX_RUNS_PER_MINUTE = 10
MAX_UPLOADS_PER_MINUTE = 10
MAX_EVENTS_PER_RUN = 1000
RETENTION_DAYS = 30


@dataclass(frozen=True)
class QuotaConfig:
    max_runs_per_minute: int = MAX_RUNS_PER_MINUTE
    max_uploads_per_minute: int = MAX_UPLOADS_PER_MINUTE
    max_events_per_run: int = MAX_EVENTS_PER_RUN
    retention_days: int = RETENTION_DAYS


class RateLimiter:
    """In-memory sliding-window limiter keyed by actor and action."""

    def __init__(self, window_seconds: float = 60.0) -> None:
        self._window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, limit: int, *, now: float | None = None) -> bool:
        current = now if now is not None else time.monotonic()
        bucket = self._hits[key]
        cutoff = current - self._window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            return False
        bucket.append(current)
        return True


rate_limiter = RateLimiter()
quotas = QuotaConfig()


def enforce_rate_limit(request: Request, actor: Actor, action: str, limit: int) -> None:
    key = f"{actor.workspace_id}:{actor.user_id}:{action}"
    if not rate_limiter.allow(key, limit):
        raise HTTPException(
            status_code=429,
            detail="rate limit exceeded",
            headers={"Retry-After": "60"},
        )
