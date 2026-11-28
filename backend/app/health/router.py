"""Process and API health endpoints."""

import asyncio

from fastapi import APIRouter, Request, Response

from app.common.schemas.health import ApiHealthResponse, HealthResponse
from app.core.config import get_settings
from app.db.redis import check_redis_connection

router = APIRouter(tags=["health"])
api_router = APIRouter(tags=["health"])


async def _dependency_status(request: Request) -> tuple[bool, bool]:
    """Check PostgreSQL and Redis concurrently without exposing errors."""
    database = getattr(request.app.state, "database", None)
    redis_client = getattr(request.app.state, "redis", None)
    database_ready, redis_ready = await asyncio.gather(
        database.check_connection() if database is not None else _not_ready(),
        check_redis_connection(redis_client)
        if redis_client is not None
        else _not_ready(),
    )
    return database_ready, redis_ready


async def _not_ready() -> bool:
    return False


@router.get("/health", response_model=HealthResponse)
async def get_health(request: Request) -> HealthResponse:
    """Report liveness separately from dependency readiness."""
    database_ready, redis_ready = await _dependency_status(request)
    return HealthResponse(
        status="ok",
        application_status="ok",
        database_status="ok" if database_ready else "unavailable",
        redis_status="ok" if redis_ready else "unavailable",
        ready=database_ready and redis_ready,
    )


@api_router.get("/health", response_model=ApiHealthResponse)
async def get_api_health(
    request: Request,
    response: Response,
) -> ApiHealthResponse:
    """Report readiness and API version information."""
    settings = get_settings()
    database_ready, redis_ready = await _dependency_status(request)
    ready = database_ready and redis_ready
    if not ready:
        response.status_code = 503
    return ApiHealthResponse(
        status="ok" if ready else "degraded",
        application_status="ok",
        database_status="ok" if database_ready else "unavailable",
        redis_status="ok" if redis_ready else "unavailable",
        ready=ready,
        service=settings.app_name,
        api_version="1.0.0",
    )
