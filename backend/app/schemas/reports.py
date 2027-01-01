"""Typed API schemas for report and source responses."""

from pydantic import BaseModel

from app.schemas.evidence import EvidenceRecord
from app.schemas.sources import SourceRecord


class SourcesResponse(BaseModel):
    sources: list[SourceRecord]
    evidence: list[EvidenceRecord]
