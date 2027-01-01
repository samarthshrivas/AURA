"""Typed schemas for document-grounded Q&A."""

from pydantic import BaseModel, Field


class DocumentCitation(BaseModel):
    document_id: str
    filename: str
    chunk_id: str
    page: int | None = None
    section: str | None = None
    snippet: str


class DocumentAnswer(BaseModel):
    question: str
    answer: str
    citations: list[DocumentCitation] = Field(default_factory=list)


class DocumentQARequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)
