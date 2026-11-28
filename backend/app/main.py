"""FastAPI application entry point."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings
from app.db.redis import close_redis_client, create_redis_client
from app.db.session import create_database
from app.health.router import router as health_router

settings = get_settings()
logging.basicConfig(level=settings.log_level.upper())


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Create and dispose shared database and Redis resources."""
    database = create_database(settings)
    redis_client = create_redis_client(settings)
    application.state.database = database
    application.state.redis = redis_client
    try:
        yield
    finally:
        try:
            await close_redis_client(redis_client)
        finally:
            await database.dispose()


app = FastAPI(
    title=settings.app_name,
    description="AI-powered personal assistant backend.",
    version="1.0.0",
    debug=settings.app_debug,
    docs_url="/docs" if settings.app_env == "development" else None,
    redoc_url="/redoc" if settings.app_env == "development" else None,
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(api_router, prefix=settings.api_v1_prefix)
