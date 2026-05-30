"""repositories/postgres/audit_repository.py — 审计日志数据仓储。

提供审计日志的创建和查询操作。
"""

from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.audit_log import AuditLog


class AuditRepository(BaseRepository[AuditLog]):
    """审计日志数据仓储，封装 AuditLog 模型的数据访问操作。

    继承自 BaseRepository，自动应用 factory_id 过滤。
    """

    def __init__(self, session: AsyncSession, factory_id: str):
        """初始化审计日志仓储。

        Args:
            session: SQLAlchemy 异步会话。
            factory_id: 工厂标识（多租户隔离）。
        """
        super().__init__(session, factory_id, AuditLog)

    async def create_log(self, user_id: str, action: str, resource: str, resource_id: str | None = None, details: dict | None = None) -> AuditLog:
        """创建一条审计日志记录。

        Args:
            user_id: 操作用户标识。
            action: 操作类型（如 create, update, delete）。
            resource: 操作资源类型（如 defect, capa）。
            resource_id: 操作资源标识（可选）。
            details: 操作详情字典（可选，默认空字典）。

        Returns:
            创建的审计日志对象。
        """
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            details=details or {},
            factory_id=self.factory_id,
        )
        self.session.add(log)
        return log

    async def find_by_user(self, user_id: str, limit: int = 50) -> list[AuditLog]:
        """按用户查询其审计日志记录。

        Args:
            user_id: 用户标识。
            limit: 最多返回条数，默认50。

        Returns:
            审计日志对象列表。
        """
        result = await self.session.execute(
            self._where(AuditLog.user_id == user_id).limit(limit)
        )
        return list(result.scalars().all())
