"""ai_network/vendor_federation — vendor federation configuration"""

from __future__ import annotations

import uuid

from ai_network.schemas import VendorFederationConfig


class VendorFederator:
    """Manages federation across multiple AI vendors."""

    def __init__(self) -> None:
        self._configs: dict[str, VendorFederationConfig] = {}

    def configure(
        self,
        vendors: list[str],
        primary: str = "",
        fallback_order: list[str] | None = None,
        strategy: str = "capability_weighted",
        max_concurrent: int = 3,
    ) -> VendorFederationConfig:
        config = VendorFederationConfig(
            config_id=f"vfc-{uuid.uuid4().hex[:8]}",
            vendors=vendors,
            primary_vendor=primary or (vendors[0] if vendors else ""),
            fallback_order=fallback_order or [v for v in vendors if v != primary],
            max_concurrent_vendors=max_concurrent,
            load_balance_strategy=strategy,
        )
        self._configs[config.config_id] = config
        return config

    def get_fallback(self, config_id: str, current_vendor: str) -> str | None:
        config = self._configs.get(config_id)
        if not config:
            return None
        try:
            idx = config.fallback_order.index(current_vendor)
            if idx + 1 < len(config.fallback_order):
                return config.fallback_order[idx + 1]
        except ValueError:
            return config.fallback_order[0] if config.fallback_order else None
        return None

    def list_configs(self) -> list[VendorFederationConfig]:
        return list(self._configs.values())
