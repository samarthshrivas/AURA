"""Typed schema for persisted evidence snippets."""

from pydantic import BaseModel


class EvidenceRecord(BaseModel):
    id: str
    source_id: str
    snippet: str
    location_hint: str | None = None
    claim_relation: str | None = None
