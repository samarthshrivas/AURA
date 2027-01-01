"""Extract and persist bounded evidence snippets from stored sources."""

import sqlite3
import uuid

from app.repositories import evidence as evidence_repo
from app.schemas.evidence import EvidenceRecord
from app.schemas.sources import SourceRecord

MAX_SNIPPET_CHARS = 1000


def store_evidence_from_sources(
    connection: sqlite3.Connection, sources: list[SourceRecord]
) -> list[EvidenceRecord]:
    """Persist one deduplicated evidence snippet per source's metadata snippet."""
    added: list[EvidenceRecord] = []
    for source in sources:
        raw = source.metadata.get("snippet")
        snippet = str(raw).strip()[:MAX_SNIPPET_CHARS] if raw else ""
        if not snippet:
            continue
        seen = evidence_repo.existing_snippets(connection, source.id)
        if snippet in seen:
            continue
        evidence_id = str(uuid.uuid4())
        evidence_repo.insert_evidence(
            connection,
            evidence_id=evidence_id,
            source_id=source.id,
            snippet=snippet,
            location_hint=source.canonical_url,
            claim_relation="supports",
        )
        added.append(
            EvidenceRecord(
                id=evidence_id,
                source_id=source.id,
                snippet=snippet,
                location_hint=source.canonical_url,
                claim_relation="supports",
            )
        )
    return added
