"""Bounded text chunking and document indexing with location metadata."""

import sqlite3

from app.repositories import documents as document_repo
from app.services.parsing import ParsedDocument

DEFAULT_CHUNK_SIZE = 800
DEFAULT_OVERLAP = 100


def chunk_text(
    text: str, *, chunk_size: int = DEFAULT_CHUNK_SIZE, overlap: int = DEFAULT_OVERLAP
) -> list[str]:
    """Split text into bounded overlapping chunks on word boundaries."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("require chunk_size > 0 and 0 <= overlap < chunk_size")
    words = text.split()
    if not words:
        return []
    chunks: list[str] = []
    step = chunk_size - overlap
    start = 0
    while start < len(words):
        piece = " ".join(words[start : start + chunk_size])
        chunks.append(piece)
        if start + chunk_size >= len(words):
            break
        start += step
    return chunks


def index_document(connection: sqlite3.Connection, document_id: str, parsed: ParsedDocument) -> int:
    """Persist chunks with page/section metadata and FTS5 index entries."""
    sources = parsed.sections if parsed.sections else [(None, parsed.text)]
    index = 0
    for section, body in sources:
        for piece in chunk_text(body):
            document_repo.insert_chunk(
                connection,
                document_id=document_id,
                chunk_index=index,
                text=piece,
                page=1,
                section=section,
            )
            index += 1
    return index
