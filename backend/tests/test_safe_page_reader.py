"""Tests for SSRF controls and safe page reading."""

import pytest

from app.tools.web import (
    FetchResult,
    PageFetchError,
    RedirectRequired,
    SafePageReader,
    UnsafeURLError,
    is_blocked_host,
    is_blocked_ip,
    validate_url,
)


@pytest.mark.parametrize(
    "address",
    ["127.0.0.1", "10.0.0.1", "192.168.1.1", "169.254.169.254", "::1", "fc00::1", "0.0.0.0"],
)
def test_blocked_ips(address: str) -> None:
    assert is_blocked_ip(address) is True


def test_public_ip_allowed() -> None:
    assert is_blocked_ip("93.184.216.34") is False


@pytest.mark.parametrize(
    "host",
    ["localhost", "service.local", "metadata.google.internal", "127.0.0.1", "169.254.169.254"],
)
def test_blocked_hosts(host: str) -> None:
    assert is_blocked_host(host) is True


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "ftp://example.org/file",
        "http://user:pass@example.org/page",
        "http://localhost/page",
        "http://169.254.169.254/latest/meta-data/",
    ],
)
def test_validate_url_rejects_unsafe_urls(url: str) -> None:
    with pytest.raises(UnsafeURLError):
        validate_url(url, resolve=False)


def test_validate_url_rejects_private_dns_resolution(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.tools.web.socket.getaddrinfo",
        lambda *_args, **_kwargs: [(2, 1, 6, "", ("10.0.0.5", 80))],
    )
    with pytest.raises(UnsafeURLError, match="blocked IP"):
        validate_url("https://example.org/page")


def test_reader_extracts_text_and_title() -> None:
    def fetch(_url: str) -> FetchResult:
        return FetchResult(
            "https://example.org/page",
            "text/html; charset=utf-8",
            "<html><head><title>Research</title></head>"
            "<body><script>ignore()</script><p>Evidence text</p></body></html>",
        )

    reader = SafePageReader(fetch=fetch, resolve_dns=False)
    page = reader.read("https://example.org/page")

    assert page.title == "Research"
    assert "Evidence text" in page.text
    assert "ignore()" not in page.text


def test_reader_enforces_size_and_content_type() -> None:
    too_large = SafePageReader(
        max_bytes=10,
        fetch=lambda _u: FetchResult("https://example.org", "text/plain", "x" * 20),
        resolve_dns=False,
    )
    with pytest.raises(PageFetchError, match="size"):
        too_large.read("https://example.org")

    wrong_type = SafePageReader(
        fetch=lambda _u: FetchResult("https://example.org", "application/pdf", "data"),
        resolve_dns=False,
    )
    with pytest.raises(PageFetchError, match="content type"):
        wrong_type.read("https://example.org")


def test_reader_revalidates_redirect_targets() -> None:
    calls: list[str] = []

    def fetch(url: str) -> FetchResult:
        calls.append(url)
        if url == "https://example.org/start":
            raise RedirectRequired("http://169.254.169.254/latest/meta-data/")
        return FetchResult(url, "text/plain", "ok")

    with pytest.raises(UnsafeURLError):
        SafePageReader(fetch=fetch, resolve_dns=False).read("https://example.org/start")
    assert calls == ["https://example.org/start"]
