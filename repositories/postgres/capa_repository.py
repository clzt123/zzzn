"""repositories/postgres/capa_repository.py"""
from datetime import datetime, timezone
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.capa import CAPA


class CAPARepository(BaseRepository[CAPA]):
    def __init__(self, session: AsyncSession, factory_id: str):
        super().__init__(session, factory_id, CAPA)

    async def find_by_capa_number(self, capa_number: str) -> CAPA | None:
        result = await self.session.execute(
            self._where(CAPA.capa_number == capa_number)
        )
        return result.scalar_one_or_none()

    async def find_overdue(self) -> list[CAPA]:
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
        result = await self.session.execute(
            self._where(CAPA.status == status).limit(limit)
        )
        return list(result.scalars().all())
