"""Health and version routes."""

from fastapi import APIRouter, HTTPException

from app.core.config import APP_NAME, APP_VERSION
from app.core.database import check_health
from app.schemas.health import HealthResponse, ReadinessResponse, VersionResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Return service liveness as JSON."""
    return HealthResponse(status="ok", service=APP_NAME, version=APP_VERSION)


@router.get("/health/ready", response_model=ReadinessResponse)
def get_readiness() -> ReadinessResponse:
    """Return readiness including on-demand database connectivity."""
    if not check_health():
        raise HTTPException(status_code=503, detail="database unavailable")
    return ReadinessResponse(status="ok", database="ok")


@router.get("/version", response_model=VersionResponse)
def get_version() -> VersionResponse:
    """Return service name and version."""
    return VersionResponse(service=APP_NAME, version=APP_VERSION)
