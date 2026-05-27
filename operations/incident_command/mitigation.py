"""operations/incident_command/mitigation — immutable timeline entries"""

from __future__ import annotations

import uuid

from operations.incident_command.schemas import MitigationAction, MitigationPlan


class MitigationTracker:
    """Tracks mitigation actions with immutable timeline."""

    def create_plan(self, incident_id: str) -> MitigationPlan:
        return MitigationPlan(
            plan_id=f"mit-plan-{uuid.uuid4().hex[:8]}",
            incident_id=incident_id,
        )

    def add_action(
        self,
        plan: MitigationPlan,
        action_type: str,
        description: str = "",
        assigned_to: str = "",
    ) -> MitigationAction:
        action = MitigationAction(
            action_id=f"mit-action-{uuid.uuid4().hex[:8]}",
            incident_id=plan.incident_id,
            action_type=action_type,
            description=description,
            assigned_to=assigned_to,
        )
        plan.actions.append(action)
        return action

    def update_status(self, action: MitigationAction, status: str) -> None:
        action.status = status

    def progress(self, plan: MitigationPlan) -> dict:
        total = len(plan.actions)
        if total == 0:
            return {"total": 0, "completed": 0, "in_progress": 0, "pending": 0, "failed": 0}
        completed = sum(1 for a in plan.actions if a.status == "completed")
        in_progress = sum(1 for a in plan.actions if a.status == "in_progress")
        pending = sum(1 for a in plan.actions if a.status == "pending")
        failed = sum(1 for a in plan.actions if a.status == "failed")
        return {"total": total, "completed": completed, "in_progress": in_progress, "pending": pending, "failed": failed}
