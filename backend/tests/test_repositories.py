from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User, UserPreferences, UserProfile
from app.repositories import (
    UserPreferencesRepository,
    UserProfileRepository,
    UserRepository,
)


@pytest.mark.asyncio
async def test_user_repository_create_read_update_delete() -> None:
    session = AsyncMock(spec=AsyncSession)
    user = User(email="user@example.com")
    repository = UserRepository(session)

    created = await repository.create(user)
    assert created is user
    session.add.assert_called_once_with(user)
    session.flush.assert_awaited_once()

    session.get.return_value = user
    assert await repository.get_by_id(user.id) is user

    await repository.update(user, {"is_active": False})
    assert user.is_active is False

    await repository.delete(user)
    session.delete.assert_awaited_once_with(user)
    assert session.flush.await_count == 3


@pytest.mark.asyncio
async def test_user_repository_normalizes_email_lookup() -> None:
    session = AsyncMock(spec=AsyncSession)
    expected_user = User(email="user@example.com")
    session.scalar.return_value = expected_user
    repository = UserRepository(session)

    result = await repository.get_by_email(" USER@Example.COM ")

    assert result is expected_user
    statement = session.scalar.call_args.args[0]
    assert "user@example.com" in str(
        statement.compile(compile_kwargs={"literal_binds": True})
    )


@pytest.mark.asyncio
async def test_profile_and_preferences_repository_queries() -> None:
    session = AsyncMock(spec=AsyncSession)
    profile = UserProfile(user_id=uuid4())
    preferences = UserPreferences(user_id=profile.user_id)
    session.scalar.side_effect = [profile, preferences]
    profile_repository = UserProfileRepository(session)
    preferences_repository = UserPreferencesRepository(session)

    assert await profile_repository.get_for_user(profile.user_id) is profile
    assert await preferences_repository.get_for_user(profile.user_id) is preferences
    assert session.scalar.await_count == 2


@pytest.mark.asyncio
async def test_repository_returns_none_for_missing_entity() -> None:
    session = AsyncMock(spec=AsyncSession)
    session.get.return_value = None

    result = await UserRepository(session).get_by_id(uuid4())

    assert result is None


@pytest.mark.asyncio
async def test_repository_rejects_primary_key_or_unknown_update_fields() -> None:
    session = AsyncMock(spec=AsyncSession)
    user = User(email="user@example.com")
    repository = UserRepository(session)

    with pytest.raises(ValueError, match="Unsupported update fields"):
        await repository.update(user, {"id": uuid4()})
    with pytest.raises(ValueError, match="Unsupported update fields"):
        await repository.update(user, {"not_a_column": True})

    session.flush.assert_not_awaited()
