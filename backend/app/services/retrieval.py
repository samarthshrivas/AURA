"""Actor-scoped FTS5 chunk retrieval (on-demand SQLite, no external vector service)."""

import re
import sqlite3

from app.core.security import Actor
from app.schemas.retrieval import ChunkMatch

FTS_SPECIAL = re.compile(r'["*():^\[\]{}<>~+\-]')
FTS_KEYWORDS = frozenset({"OR", "AND", "NOT"})


def build_fts_query(query: str) -> str:
    """Convert user text into a safe FTS5 OR query."""
    terms = [
        term
        for term in FTS_SPECIAL.sub(" ", query).split()
        if term and term.upper() not in FTS_KEYWORDS
    ]
    return " OR ".join(terms[:20])


def search_chunks(
    connection: sqlite3.Connection, query: str, actor: Actor, *, top_k: int = 5
) -> list[ChunkMatch]:
    fts_query = build_fts_query(query)
    if not fts_query or top_k <= 0:
        return []
    rows = connection.execute(
        """
        SELECT c.id AS chunk_id, c.document_id, d.filename, c.chunk_index, c.text,
               c.page, c.section, bm25(document_chunks_fts) AS score
        FROM document_chunks_fts
        JOIN document_chunks c ON c.id = document_chunks_fts.chunk_id
        JOIN documents d ON d.id = c.document_id
        WHERE document_chunks_fts MATCH ?
          AND d.workspace_id = ? AND d.owner_user_id = ?
        ORDER BY score LIMIT ?
        """,
        (fts_query, actor.workspace_id, actor.user_id, top_k),
    ).fetchall()
    return [
        ChunkMatch(
            chunk_id=row["chunk_id"],
            document_id=row["document_id"],
            filename=row["filename"],
            chunk_index=row["chunk_index"],
            text=row["text"],
            page=row["page"],
            section=row["section"],
            score=float(row["score"]),
        )
        for row in rows
    ]
