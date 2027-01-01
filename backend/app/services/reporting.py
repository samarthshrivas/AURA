"""Generate citation-backed reports grounded strictly in stored sources/evidence."""

import sqlite3
import uuid

from app.core.prompt_safety import build_grounded_prompt
from app.providers.base import LLMProvider
from app.repositories import artifacts as artifact_repo
from app.schemas.evidence import EvidenceRecord
from app.schemas.report import Citation, ReportSection, ResearchReport
from app.schemas.sources import SourceRecord
from app.services.citation_validator import validate_report_or_raise


def generate_report(
    objective: str,
    sources: list[SourceRecord],
    evidence: list[EvidenceRecord],
    llm: LLMProvider,
) -> ResearchReport:
    """Draft a report whose citations reference only stored source IDs."""
    source_by_id = {source.id: source for source in sources}
    valid_evidence = [item for item in evidence if item.source_id in source_by_id]
    summary = llm.generate(f"Summarize findings for objective: {objective}", max_tokens=300).text

    sections: list[ReportSection] = []
    for index, item in enumerate(valid_evidence, start=1):
        source = source_by_id[item.source_id]
        title = source.title or f"Source {index}"
        body = llm.generate(
            build_grounded_prompt(
                f"Write one evidence-backed sentence about '{title}'", [item.snippet]
            ),
            max_tokens=200,
        ).text
        citation = Citation(
            source_id=item.source_id,
            claim=body[:300] or item.snippet[:300],
            snippet=item.snippet,
        )
        sections.append(ReportSection(title=title, body=body, citations=[citation]))

    report = ResearchReport(
        objective=objective,
        summary=summary,
        sections=sections,
        source_ids=sorted({item.source_id for item in valid_evidence}),
    )
    validate_report_or_raise(report, set(source_by_id))
    return report


def persist_report(connection: sqlite3.Connection, run_id: str, report: ResearchReport) -> str:
    artifact_id = str(uuid.uuid4())
    artifact_repo.insert_artifact(
        connection,
        artifact_id=artifact_id,
        run_id=run_id,
        artifact_type="report",
        content=report.model_dump_json(),
        mime_type="application/json",
    )
    return artifact_id
