"""Asynchronous PostgreSQL engine, session factory, and FastAPI dependency."""

import logging
from collections.abc import AsyncIterator
from dataclasses import dataclass

from fastapi import HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class Database:
    """Owns the engine and session factory for one application process."""

    engine: AsyncEngine
    session_factory: async_sessionmaker[AsyncSession]

    async def check_connection(self) -> bool:
        """Check PostgreSQL readiness without leaking connection details."""
        try:
            async with self.engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
        except (SQLAlchemyError, OSError, TimeoutError):
            logger.warning("PostgreSQL health check failed")
            return False
        return True

    async def dispose(self) -> None:
        """Close all pooled database connections."""
        await self.engine.dispose()


def create_database(settings: Settings) -> Database:
    """Create an async engine and session factory from validated settings."""
    engine = create_async_engine(
        settings.database_url,
        echo=False,
        pool_pre_ping=True,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout,
        pool_recycle=settings.db_pool_recycle,
        connect_args={"timeout": settings.db_connect_timeout},
    )
    return Database(
        engine=engine,
        session_factory=async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        ),
    )


async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    """Yield a request-scoped session and always close it after use."""
    database: Database | None = getattr(request.app.state, "database", None)
    if database is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        )

    async with database.session_factory() as session:
        yield session
