"""operations/degradation/fallback_mode — inference fallback routing"""

from __future__ import annotations

import uuid

from operations.degradation.schemas import DegradationAction, FallbackOnlyMode


class FallbackOnlyActivator:
    """Activates fallback-only inference routing during degradation."""

    def configure(
        self,
        fallback_vendor: str = "openai",
        max_fallback_concurrency: int = 50,
    ) -> FallbackOnlyMode:
        return FallbackOnlyMode(
            config_id=f"fallback-{uuid.uuid4().hex[:8]}",
            fallback_vendor=fallback_vendor,
            max_fallback_concurrency=max_fallback_concurrency,
        )

    def activate(self, config: FallbackOnlyMode) -> DegradationAction:
        return DegradationAction(
            action_id=f"fallback-activate-{uuid.uuid4().hex[:8]}",
            action_type="fallback_only",
            target=config.fallback_vendor,
            parameters={
                "primary_vendor_disabled": True,
                "fallback_vendor": config.fallback_vendor,
                "max_fallback_concurrency": config.max_fallback_concurrency,
            },
            human_approval_required=True,
            revertible=True,
            reversion_action="restore_primary_vendor",
        )

    def restore(self, config: FallbackOnlyMode) -> DegradationAction:
        return DegradationAction(
            action_id=f"fallback-restore-{uuid.uuid4().hex[:8]}",
            action_type="restore",
            target=config.fallback_vendor,
            parameters={"action": "restore_primary_vendor"},
            human_approval_required=False,
            revertible=True,
            reversion_action="",
        )
