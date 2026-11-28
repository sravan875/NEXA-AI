"""API v1 route aggregation."""

from fastapi import APIRouter

from app.health.router import api_router as health_api_router

api_router = APIRouter()
api_router.include_router(health_api_router)
