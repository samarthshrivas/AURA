"""Document-grounded Q&A API route."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.database import connect
from app.core.security import Actor, get_current_actor
from app.providers.factory import get_llm_provider
from app.schemas.qa import DocumentAnswer, DocumentQARequest
from app.services.document_qa import answer_from_documents

router = APIRouter(prefix="/documents", tags=["documents"])
CurrentActor = Annotated[Actor, Depends(get_current_actor)]


@router.post("/qa", response_model=DocumentAnswer)
def document_qa(request: DocumentQARequest, actor: CurrentActor) -> DocumentAnswer:
    with connect() as connection:
        return answer_from_documents(
            connection, request.question, actor, get_llm_provider(), top_k=request.top_k
        )
