from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI, HTTPException
from starlette.requests import Request

from app.core.config import Settings
from app.db.session import create_database, get_db_session
from app.main import lifespan


@pytest.mark.asyncio
async def test_engine_and_session_factory_use_async_postgresql() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://user:pass@localhost:5432/test_nexa"
    )
    database = create_database(settings)
    try:
        assert database.engine.dialect.name == "postgresql"
        assert database.engine.dialect.driver == "asyncpg"
        assert database.engine.pool.size() == settings.db_pool_size
        assert database.engine.pool._max_overflow == settings.db_max_overflow
        async with database.session_factory() as session:
            assert session.is_active
    finally:
        await database.dispose()


@pytest.mark.asyncio
async def test_session_dependency_closes_request_session() -> None:
    class SessionContext:
        closed = False

        async def __aenter__(self) -> object:
            return self

        async def __aexit__(self, *_: object) -> None:
            self.closed = True

    session_context = SessionContext()

    def factory() -> SessionContext:
        return session_context

    application = FastAPI()
    application.state.database = SimpleNamespace(session_factory=factory)
    request = Request({"type": "http", "app": application})

    dependency = get_db_session(request)
    assert await anext(dependency) is session_context
    await dependency.aclose()

    assert session_context.closed


@pytest.mark.asyncio
async def test_session_dependency_returns_503_without_database() -> None:
    application = FastAPI()
    request = Request({"type": "http", "app": application})

    with pytest.raises(HTTPException) as error:
        await anext(get_db_session(request))

    assert error.value.status_code == 503


@pytest.mark.asyncio
async def test_database_health_failure_is_reported_without_connection_details() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://test_user@127.0.0.1:1/test_nexa",
        db_connect_timeout=0.1,
        db_pool_timeout=0.1,
    )
    database = create_database(settings)
    try:
        assert await database.check_connection() is False
    finally:
        await database.dispose()


@pytest.mark.asyncio
async def test_application_lifespan_closes_database_and_redis(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeDatabase:
        disposed = False

        async def dispose(self) -> None:
            self.disposed = True

    class FakeRedis:
        closed = False

    database = FakeDatabase()
    redis_client = FakeRedis()
    close_redis = AsyncMock()
    monkeypatch.setattr("app.main.create_database", lambda _: database)
    monkeypatch.setattr("app.main.create_redis_client", lambda _: redis_client)
    monkeypatch.setattr("app.main.close_redis_client", close_redis)
    application = FastAPI()

    async with lifespan(application):
        assert application.state.database is database
        assert application.state.redis is redis_client

    assert database.disposed
    close_redis.assert_awaited_once_with(redis_client)
