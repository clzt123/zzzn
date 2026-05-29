"""governance/human_oversight/approval_workflow — human approval workflow engine"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from governance.human_oversight.schemas import HumanApprovalWorkflow

PREFIX = "GHO"


class HumanApprovalWorkflowEngine:
    """Engine for managing human approval workflows."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        pending = data.get("pending_approvals", 3)
        approved = data.get("approved", 2)
        total = max(pending + approved, 1)
        rate = data.get("approval_rate", min(approved / total, 1.0))
        latency = data.get("avg_latency_ms", 250.0)
        states = data.get("workflow_states", ["pending", "in_review", "approved"])

        workflow_id = f"{PREFIX}-HA-{uuid.uuid4().hex[:8]}"

        return {
            "workflow_id": workflow_id,
            "pending_approvals": pending,
            "approval_rate": rate,
            "avg_approval_latency_ms": latency,
            "workflow_states": states,
        }

    def to_schema(self, result: dict) -> HumanApprovalWorkflow:
        return HumanApprovalWorkflow(
            workflow_id=result["workflow_id"],
            pending_approvals=result["pending_approvals"],
            approval_rate=result["approval_rate"],
            avg_approval_latency_ms=result["avg_approval_latency_ms"],
            workflow_states=result["workflow_states"],
        )
