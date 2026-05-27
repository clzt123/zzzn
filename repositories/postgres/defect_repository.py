"""repositories/postgres/defect_repository.py"""
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.defect import Defect


class DefectRepository(BaseRepository[Defect]):
    def __init__(self, session: AsyncSession, factory_id: str):
        super().__init__(session, factory_id, Defect)

    async def find_by_code(self, defect_code: str) -> Defect | None:
        result = await self.session.execute(
            self._where(Defect.defect_code == defect_code)
        )
        return result.scalar_one_or_none()

    async def find_recent(self, days: int = 7, limit: int = 20) -> list[Defect]:
        since = datetime.now(timezone.utc) - timedelta(days=days)
        result = await self.session.execute(
            self._where(Defect.created_at >= since)
            .order_by(desc(Defect.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def top_by_count(self, days: int = 7, limit: int = 10) -> list[tuple[str, int]]:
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
        since = datetime.now(timezone.utc) - timedelta(days=days)
        result = await self.session.execute(
            self._where(
                Defect.production_line == production_line,
                Defect.created_at >= since,
            ).limit(limit)
        )
        return list(result.scalars().all())
