"""Async Redis client creation, readiness checks, and shutdown."""

import logging

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import Settings

logger = logging.getLogger(__name__)


def create_redis_client(settings: Settings) -> Redis:
    """Create a lazy async Redis client using environment-backed settings."""
    return Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=settings.redis_connect_timeout,
        socket_timeout=settings.redis_socket_timeout,
        health_check_interval=30,
    )


async def check_redis_connection(client: Redis) -> bool:
    """Ping Redis and return readiness without exposing client errors."""
    try:
        return bool(await client.ping())
    except (RedisError, OSError, TimeoutError):
        logger.warning("Redis health check failed")
        return False


async def close_redis_client(client: Redis) -> None:
    """Close the Redis connection pool cleanly."""
    await client.aclose()
