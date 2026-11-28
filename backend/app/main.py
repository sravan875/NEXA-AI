"""FastAPI application entry point."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings
from app.health.router import router as health_router

settings = get_settings()
logging.basicConfig(level=settings.log_level.upper())


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown resources."""
    yield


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
