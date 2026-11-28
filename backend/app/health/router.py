"""Process and API health endpoints."""

from fastapi import APIRouter

from app.common.schemas.health import ApiHealthResponse, HealthResponse
from app.core.config import get_settings

router = APIRouter(tags=["health"])
api_router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Report that the backend process is running."""
    return HealthResponse(status="ok")


@api_router.get("/health", response_model=ApiHealthResponse)
def get_api_health() -> ApiHealthResponse:
    """Report health and API version information."""
    settings = get_settings()
    return ApiHealthResponse(
        status="ok",
        service=settings.app_name,
        api_version="1.0.0",
    )
