"""operations/degradation/low_cost_mode — budget-constrained inference"""

from __future__ import annotations

import uuid

from operations.degradation.schemas import DegradationAction, LowCostInferenceMode


class LowCostModeActivator:
    """Activates budget-constrained inference during degradation."""

    def configure(
        self,
        max_cost_per_1k_tokens: float = 0.01,
        preferred_vendors: list[str] | None = None,
    ) -> LowCostInferenceMode:
        return LowCostInferenceMode(
            config_id=f"lowcost-{uuid.uuid4().hex[:8]}",
            max_cost_per_1k_tokens=max_cost_per_1k_tokens,
            preferred_vendors=preferred_vendors or [],
            disable_expensive_models=True,
        )

    def activate(self, config: LowCostInferenceMode) -> DegradationAction:
        return DegradationAction(
            action_id=f"lowcost-activate-{uuid.uuid4().hex[:8]}",
            action_type="low_cost_mode",
            target="inference",
            parameters={
                "max_cost_per_1k_tokens": config.max_cost_per_1k_tokens,
                "preferred_vendors": config.preferred_vendors,
                "disable_expensive_models": config.disable_expensive_models,
            },
            human_approval_required=True,
            revertible=True,
            reversion_action="restore_full_cost_models",
        )

    def restore(self, config: LowCostInferenceMode) -> DegradationAction:
        return DegradationAction(
            action_id=f"lowcost-restore-{uuid.uuid4().hex[:8]}",
            action_type="restore",
            target="inference",
            parameters={"action": "restore_full_cost_models"},
            human_approval_required=False,
            revertible=True,
            reversion_action="",
        )
