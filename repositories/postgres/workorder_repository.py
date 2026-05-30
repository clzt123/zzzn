"""repositories/postgres/workorder_repository.py — 工单数据仓储。

提供工单数据的查询操作。
"""

from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.workorder import WorkOrder


class WorkOrderRepository(BaseRepository[WorkOrder]):
    """工单数据仓储，封装 WorkOrder 模型的数据访问操作。

    继承自 BaseRepository，自动应用 factory_id 过滤。
    """

    def __init__(self, session: AsyncSession, factory_id: str):
        """初始化工单仓储。

        Args:
            session: SQLAlchemy 异步会话。
            factory_id: 工厂标识（多租户隔离）。
        """
        super().__init__(session, factory_id, WorkOrder)

    async def find_by_wo_number(self, wo_number: str) -> WorkOrder | None:
        """按工单编号查询工单。

        Args:
            wo_number: 工单编号。

        Returns:
            匹配的工单对象，未找到时返回 None。
        """
        result = await self.session.execute(
            self._where(WorkOrder.wo_number == wo_number)
        )
        return result.scalar_one_or_none()

    async def find_by_line(self, production_line: str, limit: int = 50) -> list[WorkOrder]:
        """按生产线查询工单。

        Args:
            production_line: 生产线标识。
            limit: 最多返回条数，默认50。

        Returns:
            工单对象列表。
        """
        result = await self.session.execute(
            self._where(WorkOrder.production_line == production_line).limit(limit)
        )
        return list(result.scalars().all())

    async def find_active(self, limit: int = 100) -> list[WorkOrder]:
        """查询活跃状态的工单。

        Args:
            limit: 最多返回条数，默认100。

        Returns:
            活跃工单对象列表。
        """
        result = await self.session.execute(
            self._where(WorkOrder.status == "active").limit(limit)
        )
        return list(result.scalars().all())
