from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

PREFIX: str = "CAR"


def _generate_report_id() -> str:
    return (
        f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
        f"{uuid.uuid4().hex[:8]}"
    )


class AutonomyLevelAssessment(BaseModel):
    __version__: str = "1.0.0"
    assessment_id: str = Field(default_factory=lambda: f"{PREFIX}-AL-{uuid.uuid4().hex[:12]}")
    current_level: str = Field(default="LEVEL_0")
    level_score: float = Field(default=0.0, ge=0, le=1)
    assessment_criteria: List[str] = Field(default_factory=list)
    leveled_up: bool = Field(default=False)
    assessment_hash: str = Field(default="")


class DeterministicReplayCertification(BaseModel):
    __version__: str = "1.0.0"
    cert_id: str = Field(default_factory=lambda: f"{PREFIX}-DR-{uuid.uuid4().hex[:12]}")
    replay_tests_passed: int = Field(default=0, ge=0)
    replay_tests_total: int = Field(default=0, ge=0)
    replay_certification_score: float = Field(default=0.0, ge=0, le=1)
    deterministic_verified: bool = Field(default=False)
    replay_hash_chain: str = Field(default="")


class RollbackCertification(BaseModel):
    __version__: str = "1.0.0"
    cert_id: str = Field(default_factory=lambda: f"{PREFIX}-RC-{uuid.uuid4().hex[:12]}")
    rollback_tests_passed: int = Field(default=0, ge=0)
    rollback_tests_total: int = Field(default=0, ge=0)
    rollback_certification_score: float = Field(default=0.0, ge=0, le=1)
    rollback_verified: bool = Field(default=False)
    safe_rollback_hash: str = Field(default="")


class ChaosValidationCertification(BaseModel):
    __version__: str = "1.0.0"
    cert_id: str = Field(default_factory=lambda: f"{PREFIX}-CV-{uuid.uuid4().hex[:12]}")
    chaos_tests_passed: int = Field(default=0, ge=0)
    chaos_tests_total: int = Field(default=0, ge=0)
    chaos_resilience_score: float = Field(default=0.0, ge=0, le=1)
    chaos_verified: bool = Field(default=False)
    chaos_hash: str = Field(default="")


class ExplainabilityCertification(BaseModel):
    __version__: str = "1.0.0"
    cert_id: str = Field(default_factory=lambda: f"{PREFIX}-EC-{uuid.uuid4().hex[:12]}")
    explainability_score: float = Field(default=0.0, ge=0, le=1)
    explanations_validated: int = Field(default=0, ge=0)
    black_box_violations: int = Field(default=0, ge=0)
    explainability_verified: bool = Field(default=False)
    explanation_hash: str = Field(default="")


class TenantIsolationCertification(BaseModel):
    __version__: str = "1.0.0"
    cert_id: str = Field(default_factory=lambda: f"{PREFIX}-TI-{uuid.uuid4().hex[:12]}")
    tenants_validated: int = Field(default=0, ge=0)
    isolation_violations: int = Field(default=0, ge=0)
    isolation_score: float = Field(default=0.0, ge=0, le=1)
    tenant_isolation_verified: bool = Field(default=False)
    isolation_hash: str = Field(default="")


class GovernanceApprovalCertification(BaseModel):
    __version__: str = "1.0.0"
    cert_id: str = Field(default_factory=lambda: f"{PREFIX}-GA-{uuid.uuid4().hex[:12]}")
    governance_gates_passed: int = Field(default=0, ge=0)
    governance_gates_total: int = Field(default=0, ge=0)
    governance_score: float = Field(default=0.0, ge=0, le=1)
    governance_verified: bool = Field(default=False)
    approval_hash: str = Field(default="")


class AutonomousReadinessReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(default_factory=_generate_report_id)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    autonomy_level_assessment: Optional[AutonomyLevelAssessment] = Field(default=None)
    deterministic_replay_certification: Optional[DeterministicReplayCertification] = Field(default=None)
    rollback_certification: Optional[RollbackCertification] = Field(default=None)
    chaos_validation_certification: Optional[ChaosValidationCertification] = Field(default=None)
    explainability_certification: Optional[ExplainabilityCertification] = Field(default=None)
    tenant_isolation_certification: Optional[TenantIsolationCertification] = Field(default=None)
    governance_approval_certification: Optional[GovernanceApprovalCertification] = Field(default=None)
    overall_readiness_score: float = Field(default=0.0, ge=0, le=1)
    certified_level: str = Field(default="NOT_CERTIFIED")
    summary: str = Field(default="")
