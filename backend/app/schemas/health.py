"""Response schemas for the health and version endpoints."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class ReadinessResponse(BaseModel):
    status: str
    database: str


class VersionResponse(BaseModel):
    service: str
    version: str
