"""User persistence model."""

from uuid import UUID, uuid4

from sqlalchemy import Boolean, String, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base, TimestampMixin
from app.models.user_preferences import UserPreferences
from app.models.user_profile import UserProfile


class User(TimestampMixin, Base):
    """A user identity record; authentication workflows are out of scope."""

    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        UniqueConstraint("username", name="uq_users_username"),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )

    profile: Mapped[UserProfile | None] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
        uselist=False,
    )
    preferences: Mapped[UserPreferences | None] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
        uselist=False,
    )

    @validates("email")
    def normalize_email(self, _: str, value: str) -> str:
        """Normalize email before it reaches persistence."""
        normalized = value.strip().casefold()
        if not normalized:
            raise ValueError("email cannot be empty")
        return normalized

    @validates("username")
    def normalize_username(self, _: str, value: str | None) -> str | None:
        """Trim optional usernames and store blank values as NULL."""
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None
