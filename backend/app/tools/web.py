"""SSRF-safe page reader with redirect re-checks, timeouts, and size/content limits."""

import ipaddress
import re
import socket
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import urlparse

from app.schemas.page import PageContent

ALLOWED_SCHEMES = frozenset({"http", "https"})
ALLOWED_CONTENT_TYPES = ("text/html", "text/plain")
BLOCKED_HOST_SUFFIXES = (".local", ".internal", ".localhost")
MAX_REDIRECTS = 3


class UnsafeURLError(ValueError):
    """Raised when a URL fails SSRF or scheme validation."""


class PageFetchError(RuntimeError):
    """Raised when a page cannot be read within the configured limits."""


class RedirectRequired(Exception):
    """Raised by the no-redirect opener so each hop can be re-validated."""

    def __init__(self, location: str) -> None:
        super().__init__(location)
        self.location = location


@dataclass(frozen=True)
class FetchResult:
    url: str
    content_type: str
    body: str


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        raise RedirectRequired(urllib.parse.urljoin(req.full_url, newurl))


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") and self._skip > 0:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if self._skip == 0 and data.strip():
            self._parts.append(data.strip())


def is_blocked_ip(address: str) -> bool:
    """Block loopback, private, link-local, metadata, multicast, and reserved IPs."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return True
    return not (
        ip.is_global
        and not ip.is_multicast
        and not ip.is_reserved
        and not ip.is_loopback
        and not ip.is_link_local
        and not ip.is_private
    )


def is_blocked_host(host: str) -> bool:
    """Block obvious local/internal hostnames before DNS resolution."""
    lowered = host.lower().rstrip(".")
    if not lowered or lowered in ("localhost", "metadata.google.internal"):
        return True
    if lowered.endswith(BLOCKED_HOST_SUFFIXES):
        return True
    try:
        ipaddress.ip_address(lowered)
    except ValueError:
        return False
    return is_blocked_ip(lowered)


def validate_url(url: str, *, resolve: bool = True) -> str:
    """Validate scheme, credentials, host, and (optionally) resolved IP addresses."""
    parsed = urlparse(url.strip())
    if parsed.scheme.lower() not in ALLOWED_SCHEMES:
        raise UnsafeURLError("Only http and https URLs are permitted")
    if parsed.username or parsed.password or not parsed.hostname:
        raise UnsafeURLError("URL credentials or missing host are not permitted")
    if is_blocked_host(parsed.hostname):
        raise UnsafeURLError("URL resolves to a blocked host")
    if resolve:
        try:
            records = socket.getaddrinfo(parsed.hostname, parsed.port or None)
        except socket.gaierror as exc:
            raise UnsafeURLError("Host could not be resolved") from exc
        for record in records:
            if is_blocked_ip(str(record[4][0])):
                raise UnsafeURLError("URL resolves to a blocked IP address")
    return url.strip()


def extract_text(content: str, content_type: str) -> tuple[str, str]:
    """Extract plain text and title from untrusted page content."""
    if content_type.startswith("text/plain"):
        return content.strip(), ""
    parser = _TextExtractor()
    parser.feed(content)
    title_match = re.search(r"<title[^>]*>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
    title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
    return " ".join(parser._parts), title


class SafePageReader:
    """Fetch a page with SSRF checks, bounded redirects, timeout, and size/content limits."""

    def __init__(
        self,
        *,
        timeout_seconds: float = 5.0,
        max_bytes: int = 200_000,
        fetch: object | None = None,
        resolve_dns: bool = True,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_bytes = max_bytes
        self._fetch = fetch
        self._resolve_dns = resolve_dns

    def _default_fetch(self, url: str) -> FetchResult:
        opener = urllib.request.build_opener(_NoRedirectHandler())
        request = urllib.request.Request(url, headers={"User-Agent": "AURA-Reader/0.1"})
        with opener.open(request, timeout=self.timeout_seconds) as response:
            content_type = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
            raw = response.read(self.max_bytes + 1)
            return FetchResult(
                url=response.geturl(),
                content_type=content_type,
                body=raw.decode("utf-8", errors="replace"),
            )

    def read(self, url: str) -> PageContent:
        current = validate_url(url, resolve=self._resolve_dns)
        fetch = self._fetch if self._fetch is not None else self._default_fetch
        for _ in range(MAX_REDIRECTS + 1):
            try:
                result = fetch(current)  # type: ignore[operator]
            except RedirectRequired as redirect:
                current = validate_url(redirect.location, resolve=self._resolve_dns)
                continue
            if len(result.body.encode("utf-8")) > self.max_bytes:
                raise PageFetchError("Page exceeds maximum allowed size")
            if not any(
                result.content_type.startswith(allowed) for allowed in ALLOWED_CONTENT_TYPES
            ):
                raise PageFetchError(f"Unsupported content type: {result.content_type}")
            text, title = extract_text(result.body, result.content_type)
            return PageContent(
                url=url,
                final_url=result.url,
                title=title,
                text=text,
                content_type=result.content_type,
            )
        raise PageFetchError("Too many redirects")
