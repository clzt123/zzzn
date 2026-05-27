"""operations/degradation/emergency_mode — system-wide safe mode"""

from __future__ import annotations

import uuid

from operations.degradation.schemas import DegradationAction, EmergencySafeMode


class EmergencySafeModeActivator:
    """Activates system-wide emergency safe mode."""

    def configure(
        self,
        disable_all_inference: bool = True,
        allow_only_reads: bool = True,
        auto_recovery_minutes: int = 60,
    ) -> EmergencySafeMode:
        return EmergencySafeMode(
            config_id=f"emergency-{uuid.uuid4().hex[:8]}",
            disable_all_inference=disable_all_inference,
            allow_only_reads=allow_only_reads,
            notify_stakeholders=True,
            auto_recovery_minutes=auto_recovery_minutes,
        )

    def activate(self, config: EmergencySafeMode) -> DegradationAction:
        return DegradationAction(
            action_id=f"emergency-activate-{uuid.uuid4().hex[:8]}",
            action_type="emergency_safe_mode",
            target="platform",
            parameters={
                "disable_all_inference": config.disable_all_inference,
                "allow_only_reads": config.allow_only_reads,
                "notify_stakeholders": config.notify_stakeholders,
                "auto_recovery_minutes": config.auto_recovery_minutes,
            },
            human_approval_required=False,
            revertible=True,
            reversion_action="exit_emergency_mode",
        )

    def restore(self, config: EmergencySafeMode) -> DegradationAction:
        return DegradationAction(
            action_id=f"emergency-restore-{uuid.uuid4().hex[:8]}",
            action_type="restore",
            target="platform",
            parameters={"action": "exit_emergency_mode"},
            human_approval_required=True,
            revertible=True,
            reversion_action="",
        )
