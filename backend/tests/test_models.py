import pytest
from sqlalchemy import CheckConstraint, DateTime, ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.orm import configure_mappers

from app.db.base import Base
from app.models import User, UserPreferences, UserProfile


def test_all_foundation_models_are_registered() -> None:
    configure_mappers()

    assert set(Base.metadata.tables) == {
        "users",
        "user_profiles",
        "user_preferences",
    }


def test_user_normalizes_email_and_optional_username() -> None:
    user = User(email="  MiXeD@Example.COM ", username="  nexa_user  ")
    blank_username = User(email="blank@example.com", username="  ")

    assert user.email == "mixed@example.com"
    assert user.username == "nexa_user"
    assert blank_username.username is None


def test_user_rejects_empty_email() -> None:
    with pytest.raises(ValueError, match="email cannot be empty"):
        User(email="   ")


def test_user_unique_constraints_and_nullability() -> None:
    constraints = {
        constraint.name
        for constraint in User.__table__.constraints
        if isinstance(constraint, UniqueConstraint)
    }

    assert constraints == {"uq_users_email", "uq_users_username"}
    assert User.__table__.c.email.nullable is False
    assert User.__table__.c.username.nullable is True
    assert User.__table__.c.password_hash.nullable is True
    assert User.__table__.c.is_active.default.arg is True
    assert User.__table__.c.is_verified.default.arg is False


@pytest.mark.parametrize(
    ("model", "table", "constraint"),
    [
        (UserProfile, "user_profiles", "uq_user_profiles_user_id"),
        (UserPreferences, "user_preferences", "uq_user_preferences_user_id"),
    ],
)
def test_profile_and_preferences_have_one_to_one_foreign_keys(
    model: type[UserProfile] | type[UserPreferences],
    table: str,
    constraint: str,
) -> None:
    unique_names = {
        item.name
        for item in model.__table__.constraints
        if isinstance(item, UniqueConstraint)
    }
    foreign_keys = [
        item
        for item in model.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
    ]

    assert model.__tablename__ == table
    assert constraint in unique_names
    assert len(foreign_keys) == 1
    assert foreign_keys[0].ondelete == "CASCADE"


def test_relationships_are_one_to_one_and_avoid_implicit_async_io() -> None:
    configure_mappers()

    assert User.profile.property.uselist is False
    assert User.preferences.property.uselist is False
    assert User.profile.property.lazy == "raise"
    assert User.preferences.property.lazy == "raise"


def test_timestamps_are_timezone_aware_utc_defaults() -> None:
    for model in (User, UserProfile, UserPreferences):
        created_at = model.__table__.c.created_at
        updated_at = model.__table__.c.updated_at

        assert isinstance(created_at.type, DateTime)
        assert created_at.type.timezone is True
        assert updated_at.type.timezone is True
        assert created_at.server_default is not None
        assert updated_at.server_default is not None
        assert updated_at.onupdate is not None


def test_preference_defaults_and_theme_constraint() -> None:
    columns = UserPreferences.__table__.c
    checks = [
        item
        for item in UserPreferences.__table__.constraints
        if isinstance(item, CheckConstraint)
    ]

    assert columns.theme.default.arg == "system"
    assert columns.language.default.arg == "en"
    assert columns.voice_enabled.default.arg is False
    assert columns.notification_enabled.default.arg is True
    assert columns.memory_enabled.default.arg is False
    assert columns.timezone.default.arg == "UTC"
    assert columns.preferences.default.arg(None) == {}
    assert any("theme IN" in str(check.sqltext) for check in checks)
