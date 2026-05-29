"""operations/degradation/tenant_priority — priority-based routing"""

from __future__ import annotations

import uuid

from operations.degradation.schemas import DegradationAction, TenantPriorityRouting


class TenantPriorityRouter:
    """Routes traffic based on tenant priority during degradation."""

    def configure(
        self,
        priority_order: list[str] | None = None,
        throttle_low_priority: bool = True,
        reserve_capacity_pct: float = 20.0,
    ) -> TenantPriorityRouting:
        return TenantPriorityRouting(
            config_id=f"tenant-priority-{uuid.uuid4().hex[:8]}",
            priority_order=priority_order or [],
            throttle_low_priority=throttle_low_priority,
            reserve_capacity_pct=reserve_capacity_pct,
        )

    def activate(self, config: TenantPriorityRouting) -> DegradationAction:
        return DegradationAction(
            action_id=f"tenant-priority-activate-{uuid.uuid4().hex[:8]}",
            action_type="tenant_priority_routing",
            target="routing",
            parameters={
                "priority_order": config.priority_order,
                "throttle_low_priority": config.throttle_low_priority,
                "reserve_capacity_pct": config.reserve_capacity_pct,
            },
            human_approval_required=True,
            revertible=True,
            reversion_action="restore_fair_routing",
        )

    def restore(self) -> DegradationAction:
        return DegradationAction(
            action_id=f"tenant-priority-restore-{uuid.uuid4().hex[:8]}",
            action_type="restore",
            target="routing",
            parameters={"action": "restore_fair_routing"},
            human_approval_required=False,
            revertible=True,
            reversion_action="",
        )
