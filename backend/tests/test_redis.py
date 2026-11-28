from unittest.mock import AsyncMock, patch

import pytest
from redis.asyncio import Redis
from redis.exceptions import ConnectionError as RedisConnectionError

from app.core.config import Settings
from app.db.redis import (
    check_redis_connection,
    close_redis_client,
    create_redis_client,
)


class FakeRedis:
    def __init__(self, result: bool = True, error: Exception | None = None) -> None:
        self.result = result
        self.error = error
        self.closed = False

    async def ping(self) -> bool:
        if self.error is not None:
            raise self.error
        return self.result

    async def aclose(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_redis_client_uses_settings_without_connecting() -> None:
    settings = Settings(redis_url="redis://localhost:6380/3")

    client = create_redis_client(settings)
    try:
        assert isinstance(client, Redis)
        assert client.connection_pool.connection_kwargs["host"] == "localhost"
        assert client.connection_pool.connection_kwargs["port"] == 6380
        assert client.connection_pool.connection_kwargs["db"] == 3
    finally:
        await client.aclose()


@pytest.mark.asyncio
async def test_redis_health_check_success() -> None:
    assert await check_redis_connection(FakeRedis()) is True


@pytest.mark.asyncio
async def test_redis_health_check_handles_unavailable_service() -> None:
    client = FakeRedis(error=RedisConnectionError("connection refused"))

    assert await check_redis_connection(client) is False


@pytest.mark.asyncio
async def test_redis_client_closes_cleanly() -> None:
    client = FakeRedis()

    await close_redis_client(client)

    assert client.closed


@pytest.mark.asyncio
async def test_redis_client_factory_passes_timeouts() -> None:
    settings = Settings(redis_connect_timeout=1.5, redis_socket_timeout=2.5)
    fake_client = AsyncMock()
    with patch("app.db.redis.Redis.from_url", return_value=fake_client) as factory:
        client = create_redis_client(settings)

    assert client is fake_client
    factory.assert_called_once()
    assert factory.call_args.kwargs["socket_connect_timeout"] == 1.5
    assert factory.call_args.kwargs["socket_timeout"] == 2.5


@pytest.mark.asyncio
async def test_live_redis_ping_when_test_service_is_configured() -> None:
    import os

    url = os.getenv("TEST_REDIS_URL")
    if not url:
        pytest.skip("Set TEST_REDIS_URL to enable Redis integration test")

    client = Redis.from_url(url, socket_connect_timeout=1, socket_timeout=1)
    try:
        assert await client.ping() is True
    finally:
        await client.aclose()
