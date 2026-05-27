"""operations/self_healing/queue_mitigation — queue congestion recovery planning"""

from __future__ import annotations

import uuid

from operations.self_healing.schemas import QueueMitigation, RecoveryAction, RollbackStrategy


class QueueMitigationPlanner:
    """Plans recovery actions for queue congestion scenarios."""

    def plan(
        self,
        queue_name: str,
        current_depth: int,
        target_depth: int = 0,
    ) -> QueueMitigation:
        actions: list[str] = []
        if current_depth > 1000:
            actions.append("scale_consumers")
            actions.append("throttle_producers")
        elif current_depth > 100:
            actions.append("scale_consumers")
        else:
            actions.append("monitor")

        expected_recovery = max(30, current_depth // 50)

        return QueueMitigation(
            mitigation_id=f"queue-mitigation-{uuid.uuid4().hex[:8]}",
            queue_name=queue_name,
            current_depth=current_depth,
            target_depth=target_depth,
            actions=actions,
            expected_recovery_seconds=expected_recovery,
        )

    def to_action(
        self,
        mitigation: QueueMitigation,
        order: int = 0,
        trace_id: str = "",
    ) -> RecoveryAction:
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action=f"mitigate queue {mitigation.queue_name} congestion",
            rollback_action=f"restore original consumer/producer config for {mitigation.queue_name}",
        )
        return RecoveryAction(
            action_id=mitigation.mitigation_id,
            action_type="queue_mitigate",
            target=mitigation.queue_name,
            parameters={
                "current_depth": mitigation.current_depth,
                "target_depth": mitigation.target_depth,
                "actions": mitigation.actions,
            },
            order=order,
            rollback_strategy=strategy,
            trace_id=trace_id,
        )
