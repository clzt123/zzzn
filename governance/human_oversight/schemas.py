"""governance/human_oversight/schemas — Pydantic v2 schemas for human oversight"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class HumanApprovalWorkflow(BaseModel):
    """Human approval workflow tracking."""

    workflow_id: str
    __version__: str = "1.0.0"

    pending_approvals: int = Field(default=0, ge=0)
    approval_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    avg_approval_latency_ms: float = Field(default=0.0, ge=0.0)
    workflow_states: list[str] = Field(default_factory=list)


class OperatorInterventionControl(BaseModel):
    """Operator intervention control tracking."""

    intervention_id: str
    __version__: str = "1.0.0"

    interventions_triggered: int = Field(default=0, ge=0)
    intervention_acceptance_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    override_decisions: list[str] = Field(default_factory=list)
    intervention_lineage_hash: str = ""


class GovernanceEscalationRouting(BaseModel):
    """Governance escalation routing tracking."""

    escalation_id: str
    __version__: str = "1.0.0"

    escalation_levels: list[str] = Field(default_factory=list)
    escalation_count: int = Field(default=0, ge=0)
    routing_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    escalation_hash: str = ""


class ExplainabilitySnapshot(BaseModel):
    """Explainability snapshot for decision transparency."""

    snapshot_id: str
    __version__: str = "1.0.0"

    explanation_depth: int = Field(default=0, ge=0)
    explainability_score: float = Field(default=0.0, ge=0.0, le=1.0)
    decision_factors: list[str] = Field(default_factory=list)
    snapshot_hash: str = ""
    snapshot_timestamp: datetime = Field(default_factory=datetime.utcnow)


class ExecutiveOverrideMechanism(BaseModel):
    """Executive override mechanism tracking."""

    override_id: str
    __version__: str = "1.0.0"

    overrides_available: int = Field(default=0, ge=0)
    overrides_executed: int = Field(default=0, ge=0)
    override_audit_hash: str = ""
    emergency_overrides: list[str] = Field(default_factory=list)
    executive_approval_required: bool = True


class DecisionAuditTrail(BaseModel):
    """Decision audit trail for immutable record-keeping."""

    trail_id: str
    __version__: str = "1.0.0"

    audit_entries: int = Field(default=0, ge=0)
    audit_completeness: float = Field(default=0.0, ge=0.0, le=1.0)
    trail_hash_chain: str = ""
    auditor_verifications: int = Field(default=0, ge=0)
    immutable_trail: bool = True


class EnterpriseGovernanceHumanInLoopGate(BaseModel):
    """Enterprise governance human-in-the-loop gate for critical decisions."""

    gate_id: str
    __version__: str = "1.0.0"

    gate_checks_passed: int = Field(default=0, ge=0)
    gate_checks_failed: int = Field(default=0, ge=0)
    human_override_required: bool = True
    gate_decisions: list[str] = Field(default_factory=list)
    enterprise_governance_hash: str = ""


class HumanOversightReport(BaseModel):
    """Complete human oversight report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    human_approval_workflow: Optional[HumanApprovalWorkflow] = None
    operator_intervention_control: Optional[OperatorInterventionControl] = None
    governance_escalation_routing: Optional[GovernanceEscalationRouting] = None
    explainability_snapshot: Optional[ExplainabilitySnapshot] = None
    executive_override_mechanism: Optional[ExecutiveOverrideMechanism] = None
    decision_audit_trail: Optional[DecisionAuditTrail] = None
    enterprise_governance_human_in_loop_gate: Optional[EnterpriseGovernanceHumanInLoopGate] = None

    overall_oversight_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = ""
