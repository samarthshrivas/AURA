"""Search adapter: normalize provider results and persist deduplicated sources."""

import hashlib
import sqlite3
import uuid
from datetime import datetime
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from app.providers.base import SearchProvider, SearchResult
from app.repositories import sources as source_repo
from app.repositories.runs import utc_now
from app.schemas.sources import SourceRecord

TRACKING_PREFIXES = ("utm_", "fbclid", "gclid")


def normalize_url(url: str) -> str:
    """Lowercase scheme/host, drop fragments, trailing slashes, and tracking params."""
    parsed = urlparse(url.strip())
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip("/")
    query = urlencode(
        [(k, v) for k, v in parse_qsl(parsed.query) if not k.lower().startswith(TRACKING_PREFIXES)]
    )
    return urlunparse((scheme, netloc, path, "", query, ""))


def compute_content_hash(result: SearchResult) -> str:
    payload = f"{normalize_url(result.url)}|{result.title}|{result.snippet}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class SearchAdapter:
    """Collect normalized search results into persisted sources for a run."""

    def __init__(self, provider: SearchProvider) -> None:
        self._provider = provider

    def collect(
        self,
        connection: sqlite3.Connection,
        run_id: str,
        query: str,
        max_results: int = 5,
    ) -> list[SourceRecord]:
        results = self._provider.search(query, max_results=max_results)
        existing = source_repo.canonical_urls_for_run(connection, run_id)
        now = utc_now()
        added: list[SourceRecord] = []
        for result in results:
            canonical = normalize_url(result.url)
            if canonical in existing:
                continue
            existing.add(canonical)
            source_id = str(uuid.uuid4())
            source_repo.insert_source(
                connection,
                source_id=source_id,
                run_id=run_id,
                url=result.url,
                canonical_url=canonical,
                title=result.title,
                domain=urlparse(canonical).hostname,
                retrieved_at=now,
                published_at=result.published_at,
                content_hash=compute_content_hash(result),
                metadata={"snippet": result.snippet, "query": query},
            )
            added.append(
                SourceRecord(
                    id=source_id,
                    run_id=run_id,
                    url=result.url,
                    canonical_url=canonical,
                    title=result.title,
                    domain=urlparse(canonical).hostname,
                    retrieved_at=datetime.fromisoformat(now.replace("Z", "+00:00")),
                    published_at=result.published_at,
                    content_hash=compute_content_hash(result),
                    metadata={"snippet": result.snippet, "query": query},
                )
            )
        return added
