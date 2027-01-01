"""AURA FastAPI application entry point."""

from fastapi import FastAPI

from app.api.v1 import health
from app.core.config import APP_NAME, APP_VERSION

app = FastAPI(title="AURA API", version=APP_VERSION)

app.include_router(health.router, prefix="/api/v1")
app.add_api_route("/health", health.get_health, methods=["GET"], include_in_schema=False)
