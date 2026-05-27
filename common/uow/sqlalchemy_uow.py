"""common/uow/sqlalchemy_uow.py — SQLAlchemy implementation of UnitOfWork"""
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from common.uow.base import UnitOfWork


class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory: async_sessionmaker, factory_id: str):
        self._session_factory = session_factory
        self.factory_id = factory_id
        self.session: AsyncSession | None = None
        self.repositories = None  # Set by RepositoryRegistry in Phase 3

    async def __aenter__(self) -> "SqlAlchemyUnitOfWork":
        self.session = self._session_factory()
        return self

    async def commit(self) -> None:
        if self.session:
            await self.session.commit()

    async def rollback(self) -> None:
        if self.session:
            await self.session.rollback()

    async def close(self) -> None:
        if self.session:
            await self.session.close()

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None:
            await self.rollback()
        await self.close()
        return False
