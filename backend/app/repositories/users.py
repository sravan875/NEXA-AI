"""User repository queries."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Database operations for users; no authentication behavior."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)

    async def get_by_email(self, email: str) -> User | None:
        """Find a user using the same normalization as the model."""
        normalized_email = email.strip().casefold()
        return await self.session.scalar(
            select(User).where(User.email == normalized_email)
        )
