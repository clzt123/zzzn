"""Pydantic v2 schemas for the self-evolving AI constitution framework."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.utcnow()


def _new_id(prefix: str = "CAI") -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


# ---------------------------------------------------------------------------
# 1. SelfEvolvingConstitution
# ---------------------------------------------------------------------------


class SelfEvolvingConstitution(BaseModel):
    constitution_id: str = Field(default_factory=lambda: _new_id("CAI-CONST"))
    version: str = Field(default="1.0.0")
    articles: list[str] = Field(default_factory=list)
    amendments: list[dict] = Field(default_factory=list)
    evolution_epoch: int = Field(default=0)
    alignment_score: float = Field(default=0.0)
    is_active: bool = Field(default=True)
    ratified_by: list[str] = Field(default_factory=list)
    content_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 2. ConstitutionalValidation
# ---------------------------------------------------------------------------


class ConstitutionalValidation(BaseModel):
    validation_id: str = Field(default_factory=lambda: _new_id("CAI-VAL"))
    constitution_ref: str = Field(default="")
    validation_type: str = Field(default="alignment")
    checks_passed: int = Field(default=0)
    checks_failed: int = Field(default=0)
    validation_score: float = Field(default=0.0)
    issues: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# 3. PolicyMutation
# ---------------------------------------------------------------------------


class PolicyMutation(BaseModel):
    mutation_id: str = Field(default_factory=lambda: _new_id("CAI-MUT"))
    original_policy: str = Field(default="")
    mutated_policy: str = Field(default="")
    mutation_type: str = Field(default="controlled")
    mutation_signature: str = Field(default="")
    approved: bool = Field(default=False)
    rollback_hash: str = Field(default="")
    mutation_score: float = Field(default=0.0)


# ---------------------------------------------------------------------------
# 4. ConstitutionalRollback
# ---------------------------------------------------------------------------


class ConstitutionalRollback(BaseModel):
    rollback_id: str = Field(default_factory=lambda: _new_id("CAI-RB"))
    target_version: str = Field(default="")
    rollback_reason: str = Field(default="")
    affected_articles: list[str] = Field(default_factory=list)
    rollback_proof: str = Field(default="")
    executed_at: Optional[datetime] = Field(default=None)


# ---------------------------------------------------------------------------
# 5. AlignmentStability
# ---------------------------------------------------------------------------


class AlignmentStability(BaseModel):
    stability_id: str = Field(default_factory=lambda: _new_id("CAI-STAB"))
    constitution_ref: str = Field(default="")
    alignment_score: float = Field(default=0.0)
    drift_detected: bool = Field(default=False)
    stability_margin: float = Field(default=0.0)
    assessed_at: Optional[datetime] = Field(default=None)


# ---------------------------------------------------------------------------
# 6. ConstitutionalDrift
# ---------------------------------------------------------------------------


class ConstitutionalDrift(BaseModel):
    drift_id: str = Field(default_factory=lambda: _new_id("CAI-DRIFT"))
    previous_version: str = Field(default="")
    current_version: str = Field(default="")
    drift_magnitude: float = Field(default=0.0)
    drift_direction: str = Field(default="stable")
    correction_required: bool = Field(default=False)
    detected_at: Optional[datetime] = Field(default=None)


# ---------------------------------------------------------------------------
# 7. SovereignConstitutionalMemory
# ---------------------------------------------------------------------------


class SovereignConstitutionalMemory(BaseModel):
    memory_id: str = Field(default_factory=lambda: _new_id("CAI-MEM"))
    constitution_snapshot_hash: str = Field(default="")
    stored_at: Optional[datetime] = Field(default=None)
    retrieval_key: str = Field(default="")
    immutable_proof: str = Field(default="")
    lineage_ref: str = Field(default="")


# ---------------------------------------------------------------------------
# 8. ConstitutionalAIReport
# ---------------------------------------------------------------------------


class ConstitutionalAIReport(BaseModel):
    report_id: str = Field(default_factory=lambda: _new_id("CAI-REPORT"))
    generated_at: Optional[datetime] = Field(default=None)
    constitution: Optional[SelfEvolvingConstitution] = Field(default=None)
    validations: list[ConstitutionalValidation] = Field(default_factory=list)
    mutations: list[PolicyMutation] = Field(default_factory=list)
    rollbacks: list[ConstitutionalRollback] = Field(default_factory=list)
    stability: Optional[AlignmentStability] = Field(default=None)
    drifts: list[ConstitutionalDrift] = Field(default_factory=list)
    memories: list[SovereignConstitutionalMemory] = Field(default_factory=list)
    overall_constitutional_score: float = Field(default=0.0)
    summary: str = Field(default="")
