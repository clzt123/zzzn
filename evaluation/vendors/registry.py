"""evaluation/vendors/registry.py — LLM Vendor Registry (v1.0.0)

Routes vendor_name to the correct LLMVendorAdapter implementation.
Uses adapter name (deepseek/openai/anthropic) for dispatch — never if/else on type.
"""
from __future__ import annotations

from evaluation.vendors.protocol import LLMVendorAdapter


class LLMVendorRegistry:
    """Registry mapping vendor_name → LLMVendorAdapter instance.

    Adapters are registered by name (e.g. 'deepseek', 'openai', 'anthropic').
    The same vendor type can have multiple instances for different models.

    Usage:
        registry = LLMVendorRegistry()

        deepseek = DeepSeekVendorAdapter(model_name="deepseek-chat")
        registry.register("deepseek", deepseek)

        adapter = registry.get("deepseek")
        response = await adapter.chat([{"role": "user", "content": "Hello"}])
    """

    def __init__(self):
        self._adapters: dict[str, LLMVendorAdapter] = {}
        self._model_names: dict[str, str] = {}

    def register(self, vendor_name: str, adapter: LLMVendorAdapter) -> None:
        """Register an adapter for a vendor.

        Replaces any existing adapter for the same vendor_name.
        """
        self._adapters[vendor_name] = adapter
        self._model_names[vendor_name] = adapter.model_name

    def get(self, vendor_name: str) -> LLMVendorAdapter:
        """Get the adapter for a vendor.

        Returns:
            LLMVendorAdapter instance.

        Raises:
            KeyError: If no adapter is registered for this vendor_name.
        """
        try:
            return self._adapters[vendor_name]
        except KeyError:
            available = list(self._adapters.keys())
            raise KeyError(
                f"No vendor adapter registered for vendor_name='{vendor_name}'. "
                f"Available vendors: {available if available else '(none)'}"
            )

    def get_model_name(self, vendor_name: str) -> str:
        """Return the model name for a vendor."""
        return self._model_names.get(vendor_name, "unknown")

    def list_vendors(self) -> list[str]:
        """List all registered vendor names."""
        return list(self._adapters.keys())

    def get_all(self) -> dict[str, LLMVendorAdapter]:
        """Return all registered adapters."""
        return dict(self._adapters)

    def unregister(self, vendor_name: str) -> None:
        """Remove an adapter registration."""
        self._adapters.pop(vendor_name, None)
        self._model_names.pop(vendor_name, None)

    def clear(self) -> None:
        """Remove all registrations (useful for testing)."""
        self._adapters.clear()
        self._model_names.clear()

    def __contains__(self, vendor_name: str) -> bool:
        return vendor_name in self._adapters

    def __len__(self) -> int:
        return len(self._adapters)


# Global singleton — populated at benchmark time
vendor_registry = LLMVendorRegistry()
