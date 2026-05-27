"""governance/mesh/schemas — typed schemas for global governance mesh"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class DistributedPolicy(BaseModel):
    """A policy distributed across regional governance nodes."""

    policy_id: str
    __version__: str = "1.0.0"

    policy_name: str = ""
    policy_type: Literal["schema", "security", "quality", "operational", "custom"] = "custom"
    content: dict = Field(default_factory=dict)
    source_region: str = ""
    propagated_regions: list[str] = Field(default_factory=list)
    version: int = Field(default=1, ge=1)
    signed: bool = False
    signature_hash: str = ""
    active: bool = True


class RegionalGovernanceValidation(BaseModel):
    """Validation result for a policy in a specific region."""

    validation_id: str
    __version__: str = "1.0.0"

    policy_id: str
    region_id: str
    compliance_status: Literal["compliant", "non_compliant", "partial", "exempt"] = "partial"
    violations: list[str] = Field(default_factory=list)
    validated_at: datetime = Field(default_factory=datetime.utcnow)
    validator_signature: str = ""


class CrossRegionComplianceAudit(BaseModel):
    """Cross-region compliance audit result."""

    audit_id: str
    __version__: str = "1.0.0"

    audit_scope: list[str] = Field(default_factory=list)
    regions_audited: list[str] = Field(default_factory=list)
    compliance_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    non_compliant_regions: list[str] = Field(default_factory=list)
    findings: list[dict] = Field(default_factory=list)
    audit_date: datetime = Field(default_factory=datetime.utcnow)


class PolicyDriftDetection(BaseModel):
    """Detection of policy drift between two regions."""

    drift_id: str
    __version__: str = "1.0.0"

    policy_id: str
    region_a: str
    region_b: str
    drift_type: Literal["content", "version", "interpretation", "enforcement"] = "content"
    divergence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    resolved: bool = False


class GovernanceConflict(BaseModel):
    """A governance conflict detected between regions."""

    conflict_id: str
    __version__: str = "1.0.0"

    policy_id: str
    conflict_type: Literal["version_mismatch", "schema_conflict", "enforcement_gap", "regional_override"] = "version_mismatch"
    regions_involved: list[str] = Field(default_factory=list)
    description: str = ""
    severity: Literal["low", "medium", "high", "critical"] = "medium"
    resolution_status: Literal["open", "in_progress", "resolved", "escalated"] = "open"


class FederatedApprovalWorkflow(BaseModel):
    """Federated approval workflow for policy changes."""

    workflow_id: str
    __version__: str = "1.0.0"

    policy_id: str
    required_approvals: int = Field(default=1, ge=1)
    received_approvals: int = Field(default=0, ge=0)
    approvers: list[str] = Field(default_factory=list)
    approved_by: list[str] = Field(default_factory=list)
    rejected_by: list[str] = Field(default_factory=list)
    status: Literal["pending", "approved", "rejected", "expired"] = "pending"
    deadline: datetime | None = None


class SignedGovernanceManifest(BaseModel):
    """A signed manifest attesting to governance state in a region."""

    manifest_id: str
    __version__: str = "1.0.0"

    policy_ids: list[str] = Field(default_factory=list)
    region_id: str
    signed_at: datetime = Field(default_factory=datetime.utcnow)
    signatory: str = ""
    signature_hash: str = ""
    schema_version: str = "1.0.0"
    immutable: bool = True


class PolicyLineageEntry(BaseModel):
    """An immutable entry in the policy lineage chain."""

    entry_id: str
    __version__: str = "1.0.0"

    policy_id: str
    action: Literal["created", "propagated", "updated", "revoked", "conflict_resolved"] = "created"
    region: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    previous_hash: str = ""
    content_hash: str = ""
    immutable: bool = True


class GovernanceMeshReport(BaseModel):
    """Complete global governance mesh report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    policies: list[DistributedPolicy] = Field(default_factory=list)
    validations: list[RegionalGovernanceValidation] = Field(default_factory=list)
    audits: list[CrossRegionComplianceAudit] = Field(default_factory=list)
    drifts: list[PolicyDriftDetection] = Field(default_factory=list)
    conflicts: list[GovernanceConflict] = Field(default_factory=list)
    workflows: list[FederatedApprovalWorkflow] = Field(default_factory=list)
    manifests: list[SignedGovernanceManifest] = Field(default_factory=list)
    lineages: list[PolicyLineageEntry] = Field(default_factory=list)

    summary: str = ""
    mesh_health: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
