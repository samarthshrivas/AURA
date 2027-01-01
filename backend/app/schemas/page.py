"""Typed schema for safely fetched page content."""

from pydantic import BaseModel


class PageContent(BaseModel):
    url: str
    final_url: str
    title: str
    text: str
    content_type: str
