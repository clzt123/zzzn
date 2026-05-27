"""sovereign/governance/schemas — Pydantic v2 models for sovereign governance core"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class SovereignPolicyState(BaseModel):
    """Immutable sovereign policy state with cryptographic signature."""

    __version__: str = "1.0.0"

    policy_id: str = Field(default_factory=lambda: f"SVG-POL-{uuid.uuid4().hex[:8]}")
    policy_name: str = ""
    jurisdiction: str = "global"
    enforcement_status: str = "active"
    signed_manifest_hash: str = ""
    propagated_regions: int = 0
    conflict_count: int = 0
    last_audited_at: datetime = Field(default_factory=datetime.utcnow)
    lineage_ref: str = ""


class ComplianceMatrix(BaseModel):
    """Multi-jurisdiction regulatory compliance mapping."""

    __version__: str = "1.0.0"

    matrix_id: str = Field(default_factory=lambda: f"SVG-CM-{uuid.uuid4().hex[:8]}")
    governed_regions: list[str] = Field(default_factory=list)
    regulatory_frameworks: dict[str, str] = Field(default_factory=dict)
    compliance_score_pct: float = 100.0
    violation_count: int = 0
    last_assessed_at: datetime = Field(default_factory=datetime.utcnow)
    remediation_required: bool = False


class GovernanceLineage(BaseModel):
    """Immutable governance decision lineage trace."""

    __version__: str = "1.0.0"

    lineage_id: str = Field(default_factory=lambda: f"SVG-GL-{uuid.uuid4().hex[:8]}")
    source_policy_id: str = ""
    propagated_from_region: str = ""
    propagated_to_regions: list[str] = Field(default_factory=list)
    signed_hashes: list[str] = Field(default_factory=list)
    propagation_depth: int = 0
    fork_point: str | None = None
    merged_from: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class RegulatoryRiskAssessment(BaseModel):
    """AI sovereignty regulatory risk evaluation."""

    __version__: str = "1.0.0"

    assessment_id: str = Field(default_factory=lambda: f"SVG-RRA-{uuid.uuid4().hex[:8]}")
    risk_category: str = "compliance"
    severity_score: float = 0.0
    affected_regions: list[str] = Field(default_factory=list)
    regulation_refs: list[str] = Field(default_factory=list)
    mitigation_actions: list[str] = Field(default_factory=list)
    residual_risk_pct: float = 100.0
    assessed_at: datetime = Field(default_factory=datetime.utcnow)


class RegionalGovernancePartition(BaseModel):
    """Tenant-safe regional governance partitioning."""

    __version__: str = "1.0.0"

    partition_id: str = Field(default_factory=lambda: f"SVG-RGP-{uuid.uuid4().hex[:8]}")
    region_code: str = ""
    sovereign_policy_count: int = 0
    active_enforcement_rules: int = 0
    cross_border_agreements: list[str] = Field(default_factory=list)
    data_sovereignty_pct: float = 100.0
    partition_health: str = "healthy"


class CrossBorderEnforcementRecord(BaseModel):
    """Cross-border policy enforcement with propagation tracking."""

    __version__: str = "1.0.0"

    enforcement_id: str = Field(default_factory=lambda: f"SVG-CBE-{uuid.uuid4().hex[:8]}")
    source_region: str = ""
    target_region: str = ""
    policy_ref: str = ""
    enforcement_status: str = "pending"
    signature_valid: bool = False
    propagated_at: datetime = Field(default_factory=datetime.utcnow)
    rejection_reason: str | None = None


class SignedGovernanceManifest(BaseModel):
    """Cryptographically signed governance manifest for immutable ledger."""

    __version__: str = "1.0.0"

    manifest_id: str = Field(default_factory=lambda: f"SVG-SGM-{uuid.uuid4().hex[:8]}")
    policy_content_hash: str = ""
    signatory_region: str = ""
    signature_algorithm: str = "SHA-256"
    signature_value: str = ""
    issued_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime | None = None
    revoked: bool = False
    ledger_entry_hash: str = ""


class SovereignGovernanceReport(BaseModel):
    """Composite sovereign governance intelligence report."""

    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=lambda: f"SVG-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    policy_states: list[SovereignPolicyState] = Field(default_factory=list)
    compliance_matrices: list[ComplianceMatrix] = Field(default_factory=list)
    governance_lineages: list[GovernanceLineage] = Field(default_factory=list)
    regulatory_risk_assessments: list[RegulatoryRiskAssessment] = Field(default_factory=list)
    regional_partitions: list[RegionalGovernancePartition] = Field(default_factory=list)
    cross_border_records: list[CrossBorderEnforcementRecord] = Field(default_factory=list)
    signed_manifests: list[SignedGovernanceManifest] = Field(default_factory=list)
    overall_sovereignty_score: float = 100.0
    summary: str = ""
