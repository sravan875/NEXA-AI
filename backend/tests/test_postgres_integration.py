"""PostgreSQL-only model and repository integration coverage."""

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.models import User, UserPreferences, UserProfile
from app.repositories import (
    UserPreferencesRepository,
    UserProfileRepository,
    UserRepository,
)


@pytest.mark.asyncio
async def test_postgresql_constraints_relationships_and_repository_crud(
    postgres_session_factory,
) -> None:
    async with postgres_session_factory() as session:
        async with session.begin():
            users = UserRepository(session)
            profiles = UserProfileRepository(session)
            preferences = UserPreferencesRepository(session)
            user = await users.create(User(email="  PERSON@EXAMPLE.COM "))
            user_id = user.id
            profile = await profiles.create(
                UserProfile(user_id=user_id, full_name="Nexa User")
            )
            prefs = await preferences.create(
                UserPreferences(user_id=user_id, theme="dark")
            )

        assert user.email == "person@example.com"
        assert profile.created_at.tzinfo is not None
        assert prefs.preferences == {}

        async with session.begin():
            loaded = await session.scalar(
                select(User)
                .where(User.id == user_id)
                .options(selectinload(User.profile), selectinload(User.preferences))
            )
            assert loaded is not None
            assert loaded.profile is not None
            assert loaded.profile.full_name == "Nexa User"
            assert loaded.preferences is not None
            assert loaded.preferences.theme == "dark"
            await users.update(loaded, {"is_active": False})

        with pytest.raises(IntegrityError):
            async with session.begin():
                await users.create(User(email="person@example.com"))

        with pytest.raises(IntegrityError):
            async with session.begin():
                await users.create(User(email="another@example.com", username="person"))
                await users.create(User(email="third@example.com", username="person"))

        with pytest.raises(IntegrityError):
            async with session.begin():
                await profiles.create(UserProfile(user_id=user_id))

        with pytest.raises(IntegrityError):
            async with session.begin():
                await preferences.create(UserPreferences(user_id=user_id))

        async with session.begin():
            loaded = await users.get_by_id(user_id)
            assert loaded is not None
            await users.delete(loaded)

        remaining_users = await session.scalar(
            select(func.count()).select_from(User).where(User.id == user_id)
        )
        remaining_profiles = await session.scalar(
            select(func.count())
            .select_from(UserProfile)
            .where(UserProfile.user_id == user_id)
        )
        remaining_preferences = await session.scalar(
            select(func.count())
            .select_from(UserPreferences)
            .where(UserPreferences.user_id == user_id)
        )
        assert remaining_users == remaining_profiles == remaining_preferences == 0
