"""Typed schemas for citation-backed reports."""

from pydantic import BaseModel, Field


class Citation(BaseModel):
    source_id: str = Field(min_length=1)
    claim: str = Field(min_length=1)
    snippet: str


class ReportSection(BaseModel):
    title: str = Field(min_length=1)
    body: str
    citations: list[Citation] = Field(default_factory=list)


class ResearchReport(BaseModel):
    objective: str
    summary: str
    sections: list[ReportSection]
    source_ids: list[str]
