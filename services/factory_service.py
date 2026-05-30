"""services/factory_service.py — factory context management"""
from configs.settings import settings


class FactoryService:
    """工厂上下文管理服务，提供工厂列表、校验和默认工厂查询。

    所有方法均为静态方法，无需实例化即可使用。
    """

    @staticmethod
    def get_all_factories() -> list[str]:
        """获取系统中所有已注册的工厂标识符列表。

        Returns:
            list[str]: 工厂 ID 列表。
        """
        return settings.tenant.FACTORY_IDS

    @staticmethod
    def validate_factory(factory_id: str) -> bool:
        """校验给定的工厂 ID 是否在已注册工厂列表中。

        Args:
            factory_id: 待校验的工厂标识符。

        Returns:
            bool: 如果工厂 ID 有效返回 True，否则返回 False。
        """
        return factory_id in settings.tenant.FACTORY_IDS

    @staticmethod
    def get_default_factory() -> str:
        """获取系统默认工厂标识符。

        Returns:
            str: 默认工厂 ID。
        """
        return settings.tenant.DEFAULT_FACTORY_ID
