"""Health endpoint response schemas."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Basic process health response."""

    status: str


class ApiHealthResponse(HealthResponse):
    """Versioned API health response."""

    service: str
    api_version: str
