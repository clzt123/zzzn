"""services/base.py — BaseService with ServiceContext"""
from dataclasses import dataclass
from common.uow.base import UnitOfWork


@dataclass
class ServiceContext:
    factory_id: str
    user_id: str
    user_role: str


class BaseService:
    def __init__(self, uow: UnitOfWork, context: ServiceContext):
        self.uow = uow
        self.context = context
        self.factory_id = context.factory_id

    @property
    def repos(self):
        return self.uow.repositories
