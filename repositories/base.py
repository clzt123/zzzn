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
        """按主键ID查询实体。

        Args:
            id: 实体主键ID。

        Returns:
            匹配的实体对象，未找到时返回 None。
        """
        result = await self.session.execute(
            self._where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def find_all(self, limit: int = 100, offset: int = 0) -> list[ModelType]:
        """分页查询当前工厂下的所有实体。

        Args:
            limit: 每页条数，默认100。
            offset: 偏移量，默认0。

        Returns:
            实体列表。
        """
        result = await self.session.execute(
            self._where().limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def add(self, entity: ModelType) -> ModelType:
        """新增实体到会话。

        Args:
            entity: 待新增的实体对象。

        Returns:
            新增后的实体对象。
        """
        self.session.add(entity)
        return entity

    async def update(self, entity: ModelType) -> ModelType:
        """更新实体（merge方式）。

        Args:
            entity: 待更新的实体对象。

        Returns:
            更新后的实体对象。
        """
        await self.session.merge(entity)
        return entity

    async def delete(self, entity: ModelType) -> None:
        """删除实体。

        Args:
            entity: 待删除的实体对象。
        """
        await self.session.delete(entity)

    async def count(self) -> int:
        """统计当前工厂下的实体总数。

        Returns:
            实体总数。
        """
        result = await self.session.execute(
            select(func.count()).select_from(self.model).where(
                self.model.factory_id == self.factory_id
            )
        )
        return result.scalar() or 0
