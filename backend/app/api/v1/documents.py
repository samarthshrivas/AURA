"""Document upload API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile

from app.core.database import connect
from app.core.limits import enforce_rate_limit, quotas
from app.core.security import Actor, get_current_actor
from app.core.upload import UploadValidationError, validate_upload
from app.repositories import documents as document_repo

router = APIRouter(prefix="/documents", tags=["documents"])
CurrentActor = Annotated[Actor, Depends(get_current_actor)]


@router.post("", status_code=201)
async def upload_document(
    http_request: Request, file: Annotated[UploadFile, File()], actor: CurrentActor
) -> dict[str, object]:
    enforce_rate_limit(http_request, actor, "upload", quotas.max_uploads_per_minute)
    content = await file.read()
    filename = file.filename or ""
    try:
        extension = validate_upload(filename, content)
    except UploadValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    with connect() as connection:
        document_id = document_repo.insert_document(
            connection,
            actor,
            filename=filename,
            mime_type=file.content_type or "application/octet-stream",
            size_bytes=len(content),
            storage_path=f"db://documents/{extension}",
            content=content,
        )
        document = document_repo.get_document(connection, document_id, actor)
    assert document is not None
    return {
        "id": document["id"],
        "filename": document["filename"],
        "size_bytes": document["size_bytes"],
        "status": document["status"],
    }


@router.get("")
def list_documents(actor: CurrentActor) -> list[dict[str, object]]:
    with connect() as connection:
        return document_repo.list_documents(connection, actor)


@router.get("/{document_id}")
def get_document(document_id: str, actor: CurrentActor) -> dict[str, object]:
    with connect() as connection:
        document = document_repo.get_document(connection, document_id, actor)
    if document is None:
        raise HTTPException(status_code=404, detail="document not found")
    return {
        "id": document["id"],
        "filename": document["filename"],
        "size_bytes": document["size_bytes"],
        "status": document["status"],
    }
