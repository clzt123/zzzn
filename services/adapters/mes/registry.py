"""

Routes factory_id to the correct MESAdapter implementation.
Uses adapter name (foxconn/dispatch/mock) for dispatch never if/else on type.
"""
from services.adapters.mes.protocol import MESAdapter


class MESAdapterRegistry:
    """

    Adapters are registered by name (e.g. 'foxconn', 'dispatch', 'mock').
    Multiple factories can share the same adapter type but use different
    instances (bound to their respective factory_id).

    Usage:
        registry = MESAdapterRegistry()

        foxconn_lh = FoxconnMESAdapter(factory_id="lonhua")
        registry.register("lonhua", foxconn_lh)

        adapter = registry.get("lonhua")
        wo = await adapter.get_work_order("WO-12345")
    """

    def __init__(self):
        """初始化 MES 适配器注册中心。

        创建空的适配器注册表和适配器类型映射表。
        """
        self._adapters: dict[str, MESAdapter] = {}
        self._adapter_types: dict[str, str] = {}  # factory_id adapter_name

    def register(self, factory_id: str, adapter: MESAdapter) -> None:
        """Register an adapter for a specific factory.

        Replaces any existing adapter for the same factory_id.
        """
        self._adapters[factory_id] = adapter
        self._adapter_types[factory_id] = adapter.adapter_name

    def get(self, factory_id: str) -> MESAdapter:
        """Get the adapter for a factory.

        Returns:
            MESAdapter instance.

        Raises:
            KeyError: If no adapter is registered for this factory_id.
        """
        try:
            return self._adapters[factory_id]
        except KeyError:
            available = list(self._adapters.keys())
            raise KeyError(
                f"No MES adapter registered for factory_id='{factory_id}'. "
                f"Available factories: {available if available else '(none)'}"
            )

    def get_adapter_type(self, factory_id: str) -> str:
        """获取指定工厂注册的适配器类型名称。

        Args:
            factory_id: 工厂标识符。

        Returns:
            str: 适配器类型名称（如 'foxconn'、'dispatch'），未注册时返回 'unknown'。
        """
        return self._adapter_types.get(factory_id, "unknown")

    def list_factories(self) -> list[str]:
        """列出所有已注册的工厂 ID。

        Returns:
            list[str]: 工厂 ID 列表。
        """
        return list(self._adapters.keys())

    def unregister(self, factory_id: str) -> None:
        """注销指定工厂的适配器注册。

        Args:
            factory_id: 工厂标识符。
        """
        self._adapters.pop(factory_id, None)
        self._adapter_types.pop(factory_id, None)

    def clear(self) -> None:
        """清除所有适配器注册（主要用于测试）。"""
        self._adapters.clear()
        self._adapter_types.clear()

    def __contains__(self, factory_id: str) -> bool:
        """检查指定工厂是否已注册适配器。

        Args:
            factory_id: 工厂标识符。

        Returns:
            bool: 已注册返回 True，否则返回 False。
        """
        return factory_id in self._adapters


# Global singleton populated at app startup
mes_registry = MESAdapterRegistry()
