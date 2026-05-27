"""operations/self_healing/vendor_fallback — primary→fallback vendor routing"""

from __future__ import annotations

import uuid

from operations.self_healing.schemas import RecoveryAction, RollbackStrategy, VendorSwitchAction


class VendorFallbackSwitcher:
    """Manages vendor failover with rollback-safe switches."""

    _FALLBACK_MAP: dict[str, str] = {
        "anthropic": "openai",
        "openai": "anthropic",
        "google": "anthropic",
        "cohere": "openai",
    }

    def switch(
        self,
        from_vendor: str,
        reason: str,
        trace_id: str = "",
    ) -> VendorSwitchAction:
        to_vendor = self._FALLBACK_MAP.get(from_vendor, "anthropic")
        return VendorSwitchAction(
            action_id=f"vendor-switch-{uuid.uuid4().hex[:8]}",
            from_vendor=from_vendor,
            to_vendor=to_vendor,
            reason=reason,
            trace_id=trace_id,
            rollback_vendor=from_vendor,
        )

    def to_action(
        self,
        switch: VendorSwitchAction,
        order: int = 0,
    ) -> RecoveryAction:
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action=f"switch from {switch.from_vendor} to {switch.to_vendor}",
            rollback_action=f"switch back from {switch.to_vendor} to {switch.rollback_vendor}",
        )
        return RecoveryAction(
            action_id=switch.action_id,
            action_type="vendor_switch",
            target=switch.from_vendor,
            parameters={
                "from_vendor": switch.from_vendor,
                "to_vendor": switch.to_vendor,
                "reason": switch.reason,
            },
            order=order,
            rollback_strategy=strategy,
            trace_id=switch.trace_id,
        )
