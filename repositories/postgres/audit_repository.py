"""repositories/postgres/audit_repository.py"""
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.base import BaseRepository
from models.audit_log import AuditLog


class AuditRepository(BaseRepository[AuditLog]):
    def __init__(self, session: AsyncSession, factory_id: str):
        super().__init__(session, factory_id, AuditLog)

    async def create_log(self, user_id: str, action: str, resource: str, resource_id: str | None = None, details: dict | None = None) -> AuditLog:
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
        result = await self.session.execute(
            self._where(AuditLog.user_id == user_id).limit(limit)
        )
        return list(result.scalars().all())
