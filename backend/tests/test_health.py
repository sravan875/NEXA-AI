import asyncio
from unittest.mock import AsyncMock

import httpx
import pytest

from app.main import app


def _get(path: str) -> httpx.Response:
    async def request() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            return await client.get(path)

    return asyncio.run(request())


def test_root_health_preserves_liveness_when_dependencies_are_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delattr(app.state, "database", raising=False)
    monkeypatch.delattr(app.state, "redis", raising=False)

    response = _get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "application_status": "ok",
        "database_status": "unavailable",
        "redis_status": "unavailable",
        "ready": False,
    }


def test_versioned_health_reports_ready_dependencies(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database = AsyncMock()
    database.check_connection.return_value = True
    redis_client = AsyncMock()
    redis_client.ping.return_value = True
    monkeypatch.setattr(app.state, "database", database, raising=False)
    monkeypatch.setattr(app.state, "redis", redis_client, raising=False)

    response = _get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "application_status": "ok",
        "database_status": "ok",
        "redis_status": "ok",
        "ready": True,
        "service": "NEXA AI API",
        "api_version": "1.0.0",
    }


def test_versioned_health_returns_degraded_status_without_dependencies(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delattr(app.state, "database", raising=False)
    monkeypatch.delattr(app.state, "redis", raising=False)

    response = _get("/api/v1/health")

    assert response.status_code == 503
    assert response.json()["status"] == "degraded"
    assert response.json()["ready"] is False
    assert "DATABASE_URL" not in response.text


def test_development_api_documentation_is_available() -> None:
    response = _get("/openapi.json")

    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]
