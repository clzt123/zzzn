"""repositories/postgres/capa_repository.py — CAPA数据仓储。

提供纠正与预防措施(CAPA)数据的查询操作。
"""

from datetime import datetime, timezone
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.capa import CAPA


class CAPARepository(BaseRepository[CAPA]):
    """CAPA数据仓储，封装 CAPA 模型的数据访问操作。

    继承自 BaseRepository，自动应用 factory_id 过滤。
    """

    def __init__(self, session: AsyncSession, factory_id: str):
        """初始化CAPA仓储。

        Args:
            session: SQLAlchemy 异步会话。
            factory_id: 工厂标识（多租户隔离）。
        """
        super().__init__(session, factory_id, CAPA)

    async def find_by_capa_number(self, capa_number: str) -> CAPA | None:
        """按CAPA编号查询。

        Args:
            capa_number: CAPA编号。

        Returns:
            匹配的CAPA对象，未找到时返回 None。
        """
        result = await self.session.execute(
            self._where(CAPA.capa_number == capa_number)
        )
        return result.scalar_one_or_none()

    async def find_overdue(self) -> list[CAPA]:
        """查询所有逾期的CAPA（状态未关闭/拒绝且已过截止日期）。

        Returns:
            逾期的CAPA对象列表，按截止日期升序排列。
        """
        stmt = (
            select(CAPA)
            .where(CAPA.factory_id == self.factory_id)
            .where(CAPA.status.notin_(["closed", "rejected"]))
            .where(CAPA.due_date < datetime.now(timezone.utc))
            .order_by(CAPA.due_date)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def find_by_status(self, status: str, limit: int = 50) -> list[CAPA]:
        """按状态查询CAPA。

        Args:
            status: CAPA状态（如 open, in_progress, closed）。
            limit: 最多返回条数，默认50。

        Returns:
            CAPA对象列表。
        """
        result = await self.session.execute(
            self._where(CAPA.status == status).limit(limit)
        )
        return list(result.scalars().all())
