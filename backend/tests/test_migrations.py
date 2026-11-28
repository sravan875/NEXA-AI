"""Opt-in migration upgrade/downgrade/re-upgrade integration test."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine

BACKEND_DIR = Path(__file__).resolve().parents[1]


@pytest.mark.asyncio
async def test_initial_migration_upgrade_downgrade_and_reupgrade() -> None:
    database_url = os.getenv("TEST_MIGRATION_DATABASE_URL")
    if not database_url:
        pytest.skip(
            "Set TEST_MIGRATION_DATABASE_URL to enable migration integration tests"
        )
    if os.getenv("NEXA_TEST_DB_ALLOW_DESTRUCTIVE") != "1":
        pytest.skip(
            "Set NEXA_TEST_DB_ALLOW_DESTRUCTIVE=1 for the isolated test database"
        )

    parsed_url = make_url(database_url)
    if not parsed_url.database or not parsed_url.database.startswith("test_"):
        pytest.fail("TEST_MIGRATION_DATABASE_URL database name must start with 'test_'")
    if parsed_url.drivername != "postgresql+asyncpg":
        pytest.fail("TEST_MIGRATION_DATABASE_URL must use postgresql+asyncpg")

    environment = os.environ.copy()
    environment["DATABASE_URL"] = database_url

    def run_alembic(*arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "alembic", "-c", "alembic.ini", *arguments],
            cwd=BACKEND_DIR,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

    engine = create_async_engine(database_url)
    expected_tables = {"users", "user_profiles", "user_preferences"}

    async def clear_schema() -> None:
        async with engine.begin() as connection:
            for table in (
                "user_preferences",
                "user_profiles",
                "users",
                "alembic_version",
            ):
                await connection.execute(
                    text(f'DROP TABLE IF EXISTS "{table}" CASCADE')
                )

    try:
        await clear_schema()
        upgrade = run_alembic("upgrade", "head")
        assert upgrade.returncode == 0, "alembic upgrade failed (details redacted)"

        async with engine.connect() as connection:
            table_names = await connection.run_sync(
                lambda sync_connection: set(inspect(sync_connection).get_table_names())
            )
            assert expected_tables <= table_names
            unique_constraints = await connection.run_sync(
                lambda sync_connection: inspect(sync_connection).get_unique_constraints(
                    "users"
                )
            )
            indexes = await connection.run_sync(
                lambda sync_connection: inspect(sync_connection).get_indexes("users")
            )
            assert {item["name"] for item in unique_constraints} >= {
                "uq_users_email",
                "uq_users_username",
            }
            assert any(
                item["name"] == "uq_users_email" and item["unique"] for item in indexes
            )

        current = run_alembic("current")
        assert current.returncode == 0
        assert "20261128_0001" in current.stdout + current.stderr
        history = run_alembic("history")
        assert history.returncode == 0
        assert "20261128_0001" in history.stdout + history.stderr

        downgrade = run_alembic("downgrade", "-1")
        assert downgrade.returncode == 0, "alembic downgrade failed (details redacted)"
        async with engine.connect() as connection:
            table_names = await connection.run_sync(
                lambda sync_connection: set(inspect(sync_connection).get_table_names())
            )
            assert not expected_tables.intersection(table_names)

        reupgrade = run_alembic("upgrade", "head")
        assert reupgrade.returncode == 0, "alembic re-upgrade failed (details redacted)"
        async with engine.connect() as connection:
            table_names = await connection.run_sync(
                lambda sync_connection: set(inspect(sync_connection).get_table_names())
            )
            assert expected_tables <= table_names
    finally:
        await clear_schema()
        await engine.dispose()
