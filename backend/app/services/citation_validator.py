"""Validate that every citation refers to a stored source."""

from app.schemas.report import ResearchReport


class CitationIntegrityError(ValueError):
    """Raised when a report references unknown or undeclared source IDs."""


def validate_citations(report: ResearchReport, known_source_ids: set[str]) -> list[str]:
    """Return all citation integrity errors (empty list means valid)."""
    errors: list[str] = []
    declared = set(report.source_ids)

    if len(declared) != len(report.source_ids):
        errors.append("report.source_ids contains duplicates")
    for source_id in report.source_ids:
        if source_id not in known_source_ids:
            errors.append(f"unknown source ID in report: {source_id}")

    for section in report.sections:
        for citation in section.citations:
            if citation.source_id not in known_source_ids:
                errors.append(f"unknown citation source ID: {citation.source_id}")
            elif citation.source_id not in declared:
                errors.append(f"citation source ID not declared in report: {citation.source_id}")
    return errors


def validate_report_or_raise(report: ResearchReport, known_source_ids: set[str]) -> None:
    errors = validate_citations(report, known_source_ids)
    if errors:
        raise CitationIntegrityError("; ".join(errors))
