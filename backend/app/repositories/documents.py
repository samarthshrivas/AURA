"""SQLite repository for uploaded documents and chunks."""

import sqlite3
import uuid

from app.core.security import Actor
from app.repositories.runs import utc_now


def insert_document(
    connection: sqlite3.Connection,
    actor: Actor,
    filename: str,
    mime_type: str,
    size_bytes: int,
    storage_path: str,
    content: bytes | None = None,
    status: str = "uploaded",
) -> str:
    document_id = str(uuid.uuid4())
    with connection:
        connection.execute(
            """
            INSERT INTO documents (
                id, workspace_id, owner_user_id, filename, mime_type, size_bytes,
                storage_path, content, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                document_id,
                actor.workspace_id,
                actor.user_id,
                filename,
                mime_type,
                size_bytes,
                storage_path,
                content,
                status,
                utc_now(),
            ),
        )
    return document_id


def get_document(
    connection: sqlite3.Connection, document_id: str, actor: Actor
) -> dict[str, object] | None:
    row = connection.execute(
        """
        SELECT * FROM documents
        WHERE id = ? AND workspace_id = ? AND owner_user_id = ?
        """,
        (document_id, actor.workspace_id, actor.user_id),
    ).fetchone()
    return dict(row) if row else None


def list_documents(connection: sqlite3.Connection, actor: Actor) -> list[dict[str, object]]:
    rows = connection.execute(
        """
        SELECT * FROM documents
        WHERE workspace_id = ? AND owner_user_id = ?
        ORDER BY created_at DESC, rowid DESC
        """,
        (actor.workspace_id, actor.user_id),
    ).fetchall()
    return [dict(row) for row in rows]


def insert_chunk(
    connection: sqlite3.Connection,
    document_id: str,
    chunk_index: int,
    text: str,
    page: int | None = None,
    section: str | None = None,
) -> str:
    chunk_id = str(uuid.uuid4())
    with connection:
        connection.execute(
            "INSERT INTO document_chunks (id, document_id, chunk_index, text, page, section) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (chunk_id, document_id, chunk_index, text, page, section),
        )
        connection.execute(
            "INSERT INTO document_chunks_fts (chunk_id, document_id, page, section, text) "
            "VALUES (?, ?, ?, ?, ?)",
            (chunk_id, document_id, page, section, text),
        )
    return chunk_id


def get_document_content(
    connection: sqlite3.Connection, document_id: str, actor: Actor
) -> bytes | None:
    row = connection.execute(
        "SELECT content FROM documents WHERE id = ? AND workspace_id = ? AND owner_user_id = ?",
        (document_id, actor.workspace_id, actor.user_id),
    ).fetchone()
    return bytes(row["content"]) if row and row["content"] is not None else None
