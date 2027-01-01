"""Tests for citation integrity validation."""

import pytest

from app.schemas.report import Citation, ReportSection, ResearchReport
from app.services.citation_validator import (
    CitationIntegrityError,
    validate_citations,
    validate_report_or_raise,
)


def _report(source_ids: list[str], citation_ids: list[str]) -> ResearchReport:
    return ResearchReport(
        objective="Valid objective",
        summary="Summary",
        sections=[
            ReportSection(
                title="Findings",
                body="Body",
                citations=[
                    Citation(source_id=cid, claim="Claim", snippet="Snippet")
                    for cid in citation_ids
                ],
            )
        ],
        source_ids=source_ids,
    )


def test_valid_report_passes() -> None:
    report = _report(["src-1", "src-2"], ["src-1", "src-2"])
    assert validate_citations(report, {"src-1", "src-2", "src-3"}) == []
    validate_report_or_raise(report, {"src-1", "src-2"})


def test_unknown_citation_source_rejected() -> None:
    report = _report(["src-1"], ["src-1", "unknown"])
    errors = validate_citations(report, {"src-1"})
    assert any("unknown citation source ID: unknown" in error for error in errors)
    with pytest.raises(CitationIntegrityError, match="unknown"):
        validate_report_or_raise(report, {"src-1"})


def test_unknown_report_source_id_rejected() -> None:
    report = _report(["src-1", "ghost"], ["src-1"])
    errors = validate_citations(report, {"src-1"})
    assert any("unknown source ID in report: ghost" in error for error in errors)


def test_undeclared_citation_source_rejected() -> None:
    report = _report(["src-1"], ["src-2"])
    errors = validate_citations(report, {"src-1", "src-2"})
    assert any("not declared in report" in error for error in errors)


def test_duplicate_source_ids_rejected() -> None:
    report = _report(["src-1", "src-1"], ["src-1"])
    errors = validate_citations(report, {"src-1"})
    assert any("duplicates" in error for error in errors)
