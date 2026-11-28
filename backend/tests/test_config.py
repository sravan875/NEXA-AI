import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_database_url_accepts_async_postgresql_driver() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://user:pass@localhost:5432/test_nexa"
    )

    assert settings.database_url.startswith("postgresql+asyncpg://")


@pytest.mark.parametrize(
    "database_url",
    [
        "not-a-url",
        "postgresql://user:pass@localhost/test_nexa",
        "sqlite+aiosqlite:///./test.db",
    ],
)
def test_database_url_rejects_invalid_or_sync_drivers(database_url: str) -> None:
    with pytest.raises(ValidationError):
        Settings(database_url=database_url)


def test_redis_url_requires_supported_scheme() -> None:
    with pytest.raises(ValidationError):
        Settings(redis_url="http://localhost:6379")


def test_database_pool_settings_are_configurable() -> None:
    settings = Settings(db_pool_size=4, db_max_overflow=7, db_pool_timeout=12)

    assert settings.db_pool_size == 4
    assert settings.db_max_overflow == 7
    assert settings.db_pool_timeout == 12
