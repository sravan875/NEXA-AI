"""Health endpoint response schemas."""

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Liveness and dependency readiness details."""

    status: Literal["ok", "degraded"]
    application_status: Literal["ok"]
    database_status: Literal["ok", "unavailable"]
    redis_status: Literal["ok", "unavailable"]
    ready: bool


class ApiHealthResponse(HealthResponse):
    """Versioned API health response."""

    service: str
    api_version: str
