"""Typed schema for retrieved document chunks."""

from pydantic import BaseModel


class ChunkMatch(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    chunk_index: int
    text: str
    page: int | None = None
    section: str | None = None
    score: float
