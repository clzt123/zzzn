"""operations/self_healing/degraded_mode — safe degraded state transitions"""

from __future__ import annotations

import uuid

from operations.self_healing.schemas import RecoveryAction, RollbackStrategy


class DegradedModeActivator:
    """Manages safe transitions to and from degraded operating modes."""

    def activate(self, reason: str, affected_components: list[str]) -> RecoveryAction:
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action=f"activate degraded mode for: {', '.join(affected_components)}",
            rollback_action="restore full operational mode",
        )
        return RecoveryAction(
            action_id=f"degraded-{uuid.uuid4().hex[:8]}",
            action_type="degraded_mode",
            target="platform",
            parameters={"reason": reason, "affected_components": affected_components},
            order=0,
            rollback_strategy=strategy,
            human_approval_required=True,
        )

    def restore(self, previous_action: RecoveryAction) -> RecoveryAction:
        """Generate the restoration action to exit degraded mode."""
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action="restore full operational mode",
            rollback_action=f"re-activate degraded mode: {previous_action.parameters.get('reason', 'unknown')}",
        )
        return RecoveryAction(
            action_id=f"restore-{uuid.uuid4().hex[:8]}",
            action_type="degraded_mode",
            target="platform",
            parameters={"action": "restore", "previous_action_id": previous_action.action_id},
            order=0,
            rollback_strategy=strategy,
            human_approval_required=True,
        )
