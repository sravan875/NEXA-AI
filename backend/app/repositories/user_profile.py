"""User profile repository queries."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import UserProfile
from app.repositories.base import BaseRepository


class UserProfileRepository(BaseRepository[UserProfile]):
    """Database operations for one-to-one user profiles."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, UserProfile)

    async def get_for_user(self, user_id: UUID) -> UserProfile | None:
        """Find the profile for a user."""
        return await self.session.scalar(
            select(UserProfile).where(UserProfile.user_id == user_id)
        )
