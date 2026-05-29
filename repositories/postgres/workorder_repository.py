"""repositories/postgres/workorder_repository.py"""
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.workorder import WorkOrder


class WorkOrderRepository(BaseRepository[WorkOrder]):
    def __init__(self, session: AsyncSession, factory_id: str):
        super().__init__(session, factory_id, WorkOrder)

    async def find_by_wo_number(self, wo_number: str) -> WorkOrder | None:
        result = await self.session.execute(
            self._where(WorkOrder.wo_number == wo_number)
        )
        return result.scalar_one_or_none()

    async def find_by_line(self, production_line: str, limit: int = 50) -> list[WorkOrder]:
        result = await self.session.execute(
            self._where(WorkOrder.production_line == production_line).limit(limit)
        )
        return list(result.scalars().all())

    async def find_active(self, limit: int = 100) -> list[WorkOrder]:
        result = await self.session.execute(
            self._where(WorkOrder.status == "active").limit(limit)
        )
        return list(result.scalars().all())
