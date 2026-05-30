"""common/uow/base.py — 工作单元（Unit of Work）抽象基类。

定义数据库事务管理的工作单元模式抽象接口，所有具体实现必须继承此类。
"""

from abc import ABC, abstractmethod


class UnitOfWork(ABC):
    """工作单元抽象基类。

    维护一组业务操作的事务边界，确保所有操作作为一个原子单元提交或回滚。
    实现类需提供具体的数据库会话管理逻辑。

    Attributes:
        无默认属性，由子类定义具体数据库会话和仓库注册。
    """

    @abstractmethod
    async def commit(self) -> None:
        """提交当前工作单元中的所有变更。"""
        ...

    @abstractmethod
    async def rollback(self) -> None:
        """回滚当前工作单元中的所有变更。"""
        ...

    @abstractmethod
    async def close(self) -> None:
        """关闭工作单元，释放底层数据库连接资源。"""
        ...

    @abstractmethod
    async def __aenter__(self) -> "UnitOfWork":
        """异步上下文管理器入口，初始化数据库会话。

        Returns:
            当前工作单元实例。
        """
        ...

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """异步上下文管理器出口，根据异常情况提交或回滚。

        Args:
            exc_type: 异常类型，无异常时为 None。
            exc_val: 异常值。
            exc_tb: 异常回溯对象。
        """
        ...
