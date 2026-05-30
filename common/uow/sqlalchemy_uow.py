"""common/uow/sqlalchemy_uow.py — 基于 SQLAlchemy 的工作单元实现。

使用 SQLAlchemy 的异步会话管理数据库事务，支持工厂级别的数据隔离。
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from common.uow.base import UnitOfWork


class SqlAlchemyUnitOfWork(UnitOfWork):
    """基于 SQLAlchemy 异步会话的工作单元实现。

    管理数据库事务的生命周期，支持异步上下文管理器协议。

    Attributes:
        _session_factory: SQLAlchemy 异步会话工厂。
        factory_id: 工厂标识符，用于多租户数据隔离。
        session: 当前工作单元的异步数据库会话实例。
        repositories: 仓库注册表（由 RepositoryRegistry 在后续阶段注入）。
    """

    def __init__(self, session_factory: async_sessionmaker, factory_id: str):
        """初始化 SQLAlchemy 工作单元。

        Args:
            session_factory: SQLAlchemy async_sessionmaker 实例。
            factory_id: 工厂标识符。
        """
        self._session_factory = session_factory
        self.factory_id = factory_id
        self.session: AsyncSession | None = None
        self.repositories = None  # Set by RepositoryRegistry in Phase 3

    async def __aenter__(self) -> "SqlAlchemyUnitOfWork":
        """进入异步上下文，创建新的数据库会话。

        Returns:
            当前 SqlAlchemyUnitOfWork 实例。
        """
        self.session = self._session_factory()
        return self

    async def commit(self) -> None:
        """提交当前会话中的所有数据库变更。"""
        if self.session:
            await self.session.commit()

    async def rollback(self) -> None:
        """回滚当前会话中的所有数据库变更。"""
        if self.session:
            await self.session.rollback()

    async def close(self) -> None:
        """关闭当前数据库会话，释放连接。"""
        if self.session:
            await self.session.close()

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """退出异步上下文，发生异常时回滚，最后关闭会话。

        Args:
            exc_type: 异常类型，无异常时为 None。
            exc_val: 异常值。
            exc_tb: 异常回溯对象。
        """
        if exc_type is not None:
            await self.rollback()
        await self.close()
        return False
