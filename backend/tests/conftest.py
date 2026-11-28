"""Opt-in PostgreSQL integration fixtures guarded against unsafe databases."""

import os

import pytest
import pytest_asyncio
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

import app.models  # noqa: F401 - register every mapped model
from app.db.base import Base


@pytest_asyncio.fixture
async def postgres_session_factory() -> async_sessionmaker:
    """Provide an isolated test_* PostgreSQL schema when explicitly enabled."""
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set TEST_DATABASE_URL to enable PostgreSQL integration tests")
    if os.getenv("NEXA_TEST_DB_ALLOW_DESTRUCTIVE") != "1":
        pytest.skip(
            "Set NEXA_TEST_DB_ALLOW_DESTRUCTIVE=1 for the isolated test database"
        )

    parsed_url = make_url(database_url)
    if not parsed_url.database or not parsed_url.database.startswith("test_"):
        pytest.fail("TEST_DATABASE_URL database name must start with 'test_'")
    if parsed_url.drivername != "postgresql+asyncpg":
        pytest.fail("TEST_DATABASE_URL must use postgresql+asyncpg")

    engine: AsyncEngine = create_async_engine(database_url, pool_pre_ping=True)
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
            await connection.run_sync(Base.metadata.create_all)
        yield async_sessionmaker(engine, expire_on_commit=False)
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()
