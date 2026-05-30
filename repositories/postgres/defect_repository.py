"""repositories/postgres/defect_repository.py — 缺陷数据仓储。

提供缺陷数据的查询、统计和聚合能力。
"""

from datetime import datetime, timedelta, timezone
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.defect import Defect


class DefectRepository(BaseRepository[Defect]):
    """缺陷数据仓储，封装 Defect 模型的数据访问操作。

    继承自 BaseRepository，自动应用 factory_id 过滤。
    """

    def __init__(self, session: AsyncSession, factory_id: str):
        """初始化缺陷仓储。

        Args:
            session: SQLAlchemy 异步会话。
            factory_id: 工厂标识（多租户隔离）。
        """
        super().__init__(session, factory_id, Defect)

    async def find_by_code(self, defect_code: str) -> Defect | None:
        """按缺陷编码查询缺陷。

        Args:
            defect_code: 缺陷编码（如 D-001）。

        Returns:
            匹配的缺陷对象，未找到时返回 None。
        """
        result = await self.session.execute(
            self._where(Defect.defect_code == defect_code)
        )
        return result.scalar_one_or_none()

    async def find_recent(self, days: int = 7, limit: int = 20) -> list[Defect]:
        """查询最近N天内的缺陷记录，按创建时间倒序。

        Args:
            days: 回溯天数，默认7天。
            limit: 最多返回条数，默认20。

        Returns:
            缺陷对象列表。
        """
        since = datetime.now(timezone.utc) - timedelta(days=days)
        result = await self.session.execute(
            self._where(Defect.created_at >= since)
            .order_by(desc(Defect.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def top_by_count(self, days: int = 7, limit: int = 10) -> list[tuple[str, int]]:
        """统计最近N天内最多的缺陷编码（按出现次数降序）。

        Args:
            days: 统计天数，默认7天。
            limit: 返回Top N，默认10。

        Returns:
            (defect_code, count) 元组列表，按出现次数降序排列。
        """
        since = datetime.now(timezone.utc) - timedelta(days=days)
        stmt = (
            select(Defect.defect_code, func.count().label("cnt"))
            .where(Defect.factory_id == self.factory_id)
            .where(Defect.created_at >= since)
            .group_by(Defect.defect_code)
            .order_by(desc("cnt"))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return [(row[0], row[1]) for row in result.all()]

    async def find_by_line(self, production_line: str, days: int = 7, limit: int = 50) -> list[Defect]:
        """按生产线查询缺陷记录。

        Args:
            production_line: 生产线标识。
            days: 回溯天数，默认7天。
            limit: 最多返回条数，默认50。

        Returns:
            缺陷对象列表。
        """
        since = datetime.now(timezone.utc) - timedelta(days=days)
        result = await self.session.execute(
            self._where(
                Defect.production_line == production_line,
                Defect.created_at >= since,
            ).limit(limit)
        )
        return list(result.scalars().all())
