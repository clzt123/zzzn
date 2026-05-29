"""services/factory_service.py — factory context management"""
from configs.settings import settings


class FactoryService:
    @staticmethod
    def get_all_factories() -> list[str]:
        return settings.tenant.FACTORY_IDS

    @staticmethod
    def validate_factory(factory_id: str) -> bool:
        return factory_id in settings.tenant.FACTORY_IDS

    @staticmethod
    def get_default_factory() -> str:
        return settings.tenant.DEFAULT_FACTORY_ID
