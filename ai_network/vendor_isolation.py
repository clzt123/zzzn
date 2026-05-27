"""ai_network/vendor_isolation — vendor fault isolation"""

from __future__ import annotations

import uuid

from ai_network.schemas import VendorIsolationPolicy


class VendorIsolator:
    """Manages vendor fault isolation policies."""

    def __init__(self) -> None:
        self._isolations: dict[str, VendorIsolationPolicy] = {}

    def isolate(
        self,
        vendor: str,
        reason: str,
        level: str = "full",
        quarantined_models: list[str] | None = None,
    ) -> VendorIsolationPolicy:
        policy = VendorIsolationPolicy(
            isolation_id=f"vip-{uuid.uuid4().hex[:8]}",
            vendor=vendor,
            isolation_level=level,
            reason=reason,
            quarantined_models=quarantined_models or [],
            auto_isolate=True,
        )
        self._isolations[policy.isolation_id] = policy
        return policy

    def restore(self, isolation_id: str) -> bool:
        policy = self._isolations.get(isolation_id)
        if policy:
            policy.isolation_level = "none"
            return True
        return False

    def is_isolated(self, vendor: str) -> bool:
        for policy in self._isolations.values():
            if policy.vendor == vendor and policy.isolation_level != "none":
                return True
        return False

    def active_isolations(self) -> list[VendorIsolationPolicy]:
        return [p for p in self._isolations.values() if p.isolation_level != "none"]
