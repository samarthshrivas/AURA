"""Answer questions grounded in retrieved document chunks with file/page citations."""

import sqlite3

from app.core.prompt_safety import build_grounded_prompt
from app.core.security import Actor
from app.providers.base import LLMProvider
from app.schemas.qa import DocumentAnswer, DocumentCitation
from app.services.retrieval import search_chunks


def answer_from_documents(
    connection: sqlite3.Connection,
    question: str,
    actor: Actor,
    llm: LLMProvider,
    *,
    top_k: int = 5,
) -> DocumentAnswer:
    matches = search_chunks(connection, question, actor, top_k=top_k)
    if not matches:
        return DocumentAnswer(
            question=question,
            answer="No matching document evidence was found for this question.",
            citations=[],
        )

    evidence = [
        f"[{match.filename} p.{match.page} {match.section or ''}] {match.text}" for match in matches
    ]
    answer = llm.generate(build_grounded_prompt(question, evidence), max_tokens=500).text
    citations = [
        DocumentCitation(
            document_id=match.document_id,
            filename=match.filename,
            chunk_id=match.chunk_id,
            page=match.page,
            section=match.section,
            snippet=match.text[:300],
        )
        for match in matches
    ]
    return DocumentAnswer(question=question, answer=answer, citations=citations)
