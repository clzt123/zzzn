from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class LearningApprovalWorkflow(BaseModel):
    """Schema for learning approval workflow."""

    __version__: str = "1.0.0"

    approval_id: str
    pending_approvals: int = Field(default=0, ge=0)
    approved_count: int = Field(default=0, ge=0)
    approval_rate: float = Field(default=0.0, ge=0, le=1)
    approval_states: list[str] = Field(default_factory=list)
    approval_hash: str = ""


class PolicyEvolutionGovernance(BaseModel):
    """Schema for policy evolution governance."""

    __version__: str = "1.0.0"

    governance_id: str
    policy_versions: list[str] = Field(default_factory=list)
    evolution_fitness: float = Field(default=0.0, ge=0, le=1)
    policy_hash_chain: str = ""
    governance_approved: bool = False
    version_count: int = Field(default=0, ge=0)


class AdaptivePromptLineage(BaseModel):
    """Schema for adaptive prompt lineage."""

    __version__: str = "1.0.0"

    lineage_id: str
    prompt_versions: list[str] = Field(default_factory=list)
    lineage_hash: str = ""
    lineage_depth: int = Field(default=0, ge=0)
    lineage_verified: bool = False
    parent_prompt_hash: str = ""


class ReplayVerification(BaseModel):
    """Schema for replay verification."""

    __version__: str = "1.0.0"

    verification_id: str
    replay_attempts: int = Field(default=0, ge=0)
    replay_success_rate: float = Field(default=0.0, ge=0, le=1)
    replay_hash_chain: str = ""
    deterministic_verified: bool = False
    replay_steps: list[str] = Field(default_factory=list)


class RollbackVerification(BaseModel):
    """Schema for rollback verification."""

    __version__: str = "1.0.0"

    verification_id: str
    rollback_attempts: int = Field(default=0, ge=0)
    rollback_success_rate: float = Field(default=0.0, ge=0, le=1)
    rollback_hash: str = ""
    rollback_safe: bool = True
    rollback_states: list[str] = Field(default_factory=list)


class TenantIsolationEnforcement(BaseModel):
    """Schema for tenant isolation enforcement."""

    __version__: str = "1.0.0"

    enforcement_id: str
    tenant_ids: list[str] = Field(default_factory=list)
    isolation_verified: bool = True
    cross_tenant_leaks: int = Field(default=0, ge=0)
    isolation_hash: str = ""
    enforcement_level: str = "STRICT"


class BoundedLearningControl(BaseModel):
    """Schema for bounded learning control."""

    __version__: str = "1.0.0"

    control_id: str
    autonomy_level: str = "SUPERVISED"
    learning_bounds: list[str] = Field(default_factory=list)
    bound_violations: int = Field(default=0, ge=0)
    is_bounded: bool = True
    control_hash: str = ""


class ProductionSandboxReport(BaseModel):
    """Schema for production sandbox report."""

    __version__: str = "1.0.0"

    report_id: str
    generated_at: datetime
    learning_approval_workflow: Optional[LearningApprovalWorkflow] = None
    policy_evolution_governance: Optional[PolicyEvolutionGovernance] = None
    adaptive_prompt_lineage: Optional[AdaptivePromptLineage] = None
    replay_verification: Optional[ReplayVerification] = None
    rollback_verification: Optional[RollbackVerification] = None
    tenant_isolation_enforcement: Optional[TenantIsolationEnforcement] = None
    bounded_learning_control: Optional[BoundedLearningControl] = None
    overall_sandbox_score: float = Field(default=0.0, ge=0, le=1)
    summary: str = ""
