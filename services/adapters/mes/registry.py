"""adapters/mes/registry.py â?MES Adapter Registry (v1.0.0)

Routes factory_id to the correct MESAdapter implementation.
Uses adapter name (foxconn/dispatch/mock) for dispatch â?never if/else on type.
"""
from services.adapters.mes.protocol import MESAdapter


class MESAdapterRegistry:
    """Registry mapping factory_id â?MESAdapter instance.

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
        self._adapters: dict[str, MESAdapter] = {}
        self._adapter_types: dict[str, str] = {}  # factory_id â?adapter_name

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
        """Return the adapter type name for a factory (e.g. 'foxconn')."""
        return self._adapter_types.get(factory_id, "unknown")

    def list_factories(self) -> list[str]:
        """List all registered factory IDs."""
        return list(self._adapters.keys())

    def unregister(self, factory_id: str) -> None:
        """Remove an adapter registration."""
        self._adapters.pop(factory_id, None)
        self._adapter_types.pop(factory_id, None)

    def clear(self) -> None:
        """Remove all registrations (useful for testing)."""
        self._adapters.clear()
        self._adapter_types.clear()

    def __contains__(self, factory_id: str) -> bool:
        return factory_id in self._adapters


# Global singleton â?populated at app startup
mes_registry = MESAdapterRegistry()
