"""Typed schemas for persisted sources and evidence."""

from datetime import datetime

from pydantic import BaseModel


class SourceRecord(BaseModel):
    id: str
    run_id: str
    url: str
    canonical_url: str
    title: str | None
    domain: str | None
    retrieved_at: datetime
    published_at: str | None
    content_hash: str
    metadata: dict[str, object]
