"""AURA FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import health
from app.core.config import APP_VERSION, get_settings

app = FastAPI(title="AURA API", version=APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(get_settings().cors_origins),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    allow_credentials=False,
)

app.include_router(health.router, prefix="/api/v1")
app.add_api_route("/health", health.get_health, methods=["GET"], include_in_schema=False)
