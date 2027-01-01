"""AURA FastAPI application entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import approvals, document_qa, documents, events, health, reports, runs
from app.core.config import APP_VERSION, get_settings
from app.core.database import connect
from app.core.logging import configure_logging
from app.core.middleware import TraceMiddleware
from app.core.security import get_current_actor
from app.repositories.migrations import apply_migrations
from app.repositories.runs import ensure_actor


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    with connect() as connection:
        apply_migrations(connection)
        ensure_actor(connection, get_current_actor())
    yield


configure_logging()
app = FastAPI(title="AURA API", version=APP_VERSION, lifespan=lifespan)
app.add_middleware(TraceMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(get_settings().cors_origins),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    allow_credentials=False,
)

app.include_router(health.router, prefix="/api/v1")
app.include_router(runs.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(approvals.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(document_qa.router, prefix="/api/v1")
app.add_api_route("/health", health.get_health, methods=["GET"], include_in_schema=False)
