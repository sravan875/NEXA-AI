"""Async CRUD repository primitives."""

from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Provide transaction-neutral CRUD operations for one mapped model."""

    def __init__(self, session: AsyncSession, model: type[ModelT]) -> None:
        self.session = session
        self.model = model

    async def create(self, entity: ModelT) -> ModelT:
        """Add and flush an entity within the caller's transaction."""
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def get_by_id(self, entity_id: UUID) -> ModelT | None:
        """Return an entity by UUID, or None when it does not exist."""
        return await self.session.get(self.model, entity_id)

    async def update(self, entity: ModelT, changes: dict[str, object]) -> ModelT:
        """Apply mapped column changes and flush without committing."""
        mapper = self.model.__mapper__
        column_keys = {attribute.key for attribute in mapper.column_attrs}
        primary_keys = {column.key for column in mapper.primary_key}
        unknown = set(changes) - column_keys
        if unknown or (set(changes) & primary_keys):
            invalid = sorted(unknown | (set(changes) & primary_keys))
            raise ValueError(f"Unsupported update fields: {', '.join(invalid)}")

        for field, value in changes.items():
            setattr(entity, field, value)
        await self.session.flush()
        return entity

    async def delete(self, entity: ModelT) -> None:
        """Mark an entity for deletion and flush within the caller's transaction."""
        await self.session.delete(entity)
        await self.session.flush()
