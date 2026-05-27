"""repositories/registry.py — RepositoryRegistry for UoW injection"""
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.postgres.defect_repository import DefectRepository
from repositories.postgres.workorder_repository import WorkOrderRepository
from repositories.postgres.capa_repository import CAPARepository
from repositories.postgres.audit_repository import AuditRepository
from repositories.postgres.user_repository import UserRepository


class RepositoryRegistry:
    """Lazy-loading registry of all repositories, scoped to a UoW session."""

    def __init__(self, session: AsyncSession, factory_id: str):
        self._session = session
        self._factory_id = factory_id
        self._cache: dict[str, object] = {}

    @property
    def defect(self):
        if "defect" not in self._cache:
            self._cache["defect"] = DefectRepository(self._session, self._factory_id)
        return self._cache["defect"]

    @property
    def workorder(self):
        if "workorder" not in self._cache:
            self._cache["workorder"] = WorkOrderRepository(self._session, self._factory_id)
        return self._cache["workorder"]

    @property
    def capa(self):
        if "capa" not in self._cache:
            self._cache["capa"] = CAPARepository(self._session, self._factory_id)
        return self._cache["capa"]

    @property
    def audit(self):
        if "audit" not in self._cache:
            self._cache["audit"] = AuditRepository(self._session, self._factory_id)
        return self._cache["audit"]

    @property
    def user(self):
        if "user" not in self._cache:
            self._cache["user"] = UserRepository(self._session, self._factory_id)
        return self._cache["user"]
