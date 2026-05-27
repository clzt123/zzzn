"""repositories/base.py — BaseRepository with mandatory factory_id filtering"""
from typing import TypeVar, Generic
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from models.base import BaseModel

ModelType = TypeVar("ModelType", bound=BaseModel)


class BaseRepository(Generic[ModelType]):
    def __init__(self, session: AsyncSession, factory_id: str, model: type[ModelType]):
        self.session = session
        self.factory_id = factory_id
        self.model = model

    def _where(self, *extra_conditions):
        """Build a SELECT with mandatory factory_id filter plus optional conditions."""
        stmt = select(self.model).where(self.model.factory_id == self.factory_id)
        for cond in extra_conditions:
            stmt = stmt.where(cond)
        return stmt

    async def find_by_id(self, id: str) -> ModelType | None:
        result = await self.session.execute(
            self._where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def find_all(self, limit: int = 100, offset: int = 0) -> list[ModelType]:
        result = await self.session.execute(
            self._where().limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def add(self, entity: ModelType) -> ModelType:
        self.session.add(entity)
        return entity

    async def update(self, entity: ModelType) -> ModelType:
        await self.session.merge(entity)
        return entity

    async def delete(self, entity: ModelType) -> None:
        await self.session.delete(entity)

    async def count(self) -> int:
        result = await self.session.execute(
            select(func.count()).select_from(self.model).where(
                self.model.factory_id == self.factory_id
            )
        )
        return result.scalar() or 0
