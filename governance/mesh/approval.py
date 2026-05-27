"""governance/mesh/approval — federated approval workflow engine"""

from __future__ import annotations

import uuid
from datetime import datetime

from governance.mesh.schemas import FederatedApprovalWorkflow


class FederatedApprovalEngine:
    """Manages federated approval workflows for policy changes."""

    def __init__(self) -> None:
        self._workflows: dict[str, FederatedApprovalWorkflow] = {}

    def create_workflow(
        self,
        policy_id: str,
        required_approvals: int,
        approvers: list[str],
        deadline: datetime | None = None,
    ) -> FederatedApprovalWorkflow:
        """Create a new federated approval workflow."""
        workflow = FederatedApprovalWorkflow(
            workflow_id=f"WF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            policy_id=policy_id,
            required_approvals=required_approvals,
            approvers=list(approvers),
            deadline=deadline,
        )
        self._workflows[workflow.workflow_id] = workflow
        return workflow

    def approve(self, workflow_id: str, approver: str) -> FederatedApprovalWorkflow:
        """Record an approval from an approver."""
        workflow = self._workflows.get(workflow_id)
        if workflow is None:
            workflow = FederatedApprovalWorkflow(
                workflow_id=workflow_id,
                policy_id="unknown",
                required_approvals=1,
                approvers=[approver],
            )
            self._workflows[workflow_id] = workflow

        if approver not in workflow.approved_by and approver not in workflow.rejected_by:
            workflow.approved_by.append(approver)
            workflow.received_approvals = len(workflow.approved_by)

        if workflow.received_approvals >= workflow.required_approvals:
            workflow.status = "approved"

        return workflow

    def reject(self, workflow_id: str, approver: str, reason: str = "") -> FederatedApprovalWorkflow:
        """Record a rejection from an approver."""
        workflow = self._workflows.get(workflow_id)
        if workflow is None:
            workflow = FederatedApprovalWorkflow(
                workflow_id=workflow_id,
                policy_id="unknown",
                required_approvals=1,
                approvers=[approver],
            )
            self._workflows[workflow_id] = workflow

        if approver not in workflow.rejected_by and approver not in workflow.approved_by:
            workflow.rejected_by.append(approver)
            workflow.status = "rejected"

        return workflow

    def status(self, workflow_id: str) -> FederatedApprovalWorkflow | None:
        """Get the current status of a workflow."""
        return self._workflows.get(workflow_id)
