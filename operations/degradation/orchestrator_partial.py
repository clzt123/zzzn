"""operations/degradation/orchestrator_partial — selective component disable"""

from __future__ import annotations

import uuid

from operations.degradation.schemas import DegradationAction, OrchestratorPartial


class OrchestratorPartialDisabler:
    """Selectively disables orchestrator components during degradation."""

    def configure(
        self,
        disable_components: list[str] | None = None,
        keep_critical_path: bool = True,
        max_queue_depth: int = 100,
    ) -> OrchestratorPartial:
        return OrchestratorPartial(
            config_id=f"orch-partial-{uuid.uuid4().hex[:8]}",
            disable_components=disable_components or [],
            keep_critical_path=keep_critical_path,
            max_queue_depth=max_queue_depth,
        )

    def disable(self, config: OrchestratorPartial) -> DegradationAction:
        return DegradationAction(
            action_id=f"orch-disable-{uuid.uuid4().hex[:8]}",
            action_type="orchestrator_partial_disable",
            target="orchestrator",
            parameters={
                "disable_components": config.disable_components,
                "keep_critical_path": config.keep_critical_path,
                "max_queue_depth": config.max_queue_depth,
            },
            human_approval_required=True,
            revertible=True,
            reversion_action="restore_orchestrator_components",
        )

    def restore(self, config: OrchestratorPartial) -> DegradationAction:
        return DegradationAction(
            action_id=f"orch-restore-{uuid.uuid4().hex[:8]}",
            action_type="restore",
            target="orchestrator",
            parameters={"action": "restore_orchestrator_components", "components": config.disable_components},
            human_approval_required=False,
            revertible=True,
            reversion_action="",
        )
