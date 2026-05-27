from __future__ import annotations

import hashlib
import uuid

from .schemas import LearningApprovalWorkflow


class LearningApprovalWorkflowEngine:
    """Computes approval rate from pending and approved counts."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        approval_id = data.get("approval_id", f"LPS-LA-{uuid.uuid4().hex[:12]}")
        pending_approvals = data.get("pending_approvals", 0)
        approved_count = data.get("approved_count", 0)
        approval_states = data.get("approval_states", ["pending", "reviewed", "approved"])

        if "approval_rate" in data:
            approval_rate = data["approval_rate"]
        else:
            total = pending_approvals + approved_count
            approval_rate = (approved_count / total) if total > 0 else 0.0

        # Hash approval states
        chain = hashlib.sha256()
        for state in approval_states:
            chain.update(state.encode())
        approval_hash = data.get("approval_hash", chain.hexdigest())

        return {
            "approval_id": approval_id,
            "pending_approvals": pending_approvals,
            "approved_count": approved_count,
            "approval_rate": approval_rate,
            "approval_states": approval_states,
            "approval_hash": approval_hash,
        }

    def to_schema(self, result: dict) -> LearningApprovalWorkflow:
        return LearningApprovalWorkflow(
            approval_id=result["approval_id"],
            pending_approvals=result["pending_approvals"],
            approved_count=result["approved_count"],
            approval_rate=result["approval_rate"],
            approval_states=result["approval_states"],
            approval_hash=result["approval_hash"],
        )
