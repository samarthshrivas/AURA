"""Health check routes."""

from fastapi import APIRouter

from app.core.config import APP_NAME, APP_VERSION
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Return service liveness as JSON."""
    return HealthResponse(status="ok", service=APP_NAME, version=APP_VERSION)
