"""Environment-backed application settings."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from redis.connection import parse_url as parse_redis_url
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        hide_input_in_errors=True,
    )

    app_name: str = "NEXA AI API"
    app_env: str = "development"
    app_debug: bool = False
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    database_url: str = Field(
        default="postgresql+asyncpg://nexa:nexa_dev_password@localhost:5432/nexa_ai",
        repr=False,
    )
    db_pool_size: int = Field(default=10, ge=1)
    db_max_overflow: int = Field(default=20, ge=0)
    db_pool_timeout: float = Field(default=30, gt=0)
    db_pool_recycle: int = Field(default=1800, ge=0)
    db_connect_timeout: float = Field(default=5, gt=0)
    redis_url: str = Field(default="redis://localhost:6379/0", repr=False)
    redis_connect_timeout: float = Field(default=2, gt=0)
    redis_socket_timeout: float = Field(default=2, gt=0)

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        """Require SQLAlchemy's async PostgreSQL driver URL."""
        try:
            url = make_url(value)
        except (ArgumentError, ValueError) as exc:
            raise ValueError("DATABASE_URL must be a valid PostgreSQL URL") from exc
        if url.drivername != "postgresql+asyncpg":
            raise ValueError("DATABASE_URL must use postgresql+asyncpg")
        return value

    @field_validator("redis_url")
    @classmethod
    def validate_redis_url(cls, value: str) -> str:
        """Validate Redis URL structure without exposing credentials."""
        try:
            parse_redis_url(value)
        except ValueError as exc:
            raise ValueError("REDIS_URL must be a valid Redis URL") from exc
        return value


@lru_cache
def get_settings() -> Settings:
    """Return a cached settings instance for this process."""
    return Settings()
