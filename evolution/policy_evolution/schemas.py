from __future__ import annotations

"""Pydantic v2 schemas for the autonomous policy evolution framework."""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field

PREFIX = "EPE"


def _utcnow() -> datetime:
    return datetime.utcnow()


def _new_id(suffix: str) -> str:
    return f"{PREFIX}-{suffix}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid4().hex[:8]}"


# ---------------------------------------------------------------------------
# 1. ProvablySafeMutation
# ---------------------------------------------------------------------------


class ProvablySafeMutation(BaseModel):
    """A policy mutation that has been formally verified for safety."""

    __version__: str = "1.0.0"

    mutation_id: str = Field(default_factory=lambda: _new_id("SM"))
    original_policy: str = Field(default="")
    mutated_policy: str = Field(default="")
    safety_score: float = Field(default=0.0, ge=0.0, le=1.0)
    formal_proof_hash: str = Field(default="")
    mutation_accepted: bool = Field(default=False)


# ---------------------------------------------------------------------------
# 2. ConstitutionalInheritance
# ---------------------------------------------------------------------------


class ConstitutionalInheritance(BaseModel):
    """Tracks constitutional inheritance between parent and child constitutions."""

    __version__: str = "1.0.0"

    inheritance_id: str = Field(default_factory=lambda: _new_id("CI"))
    parent_constitution: str = Field(default="")
    child_constitution: str = Field(default="")
    inheritance_violations: list[str] = Field(default_factory=list)
    constitutional_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    inheritance_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 3. ConflictDetectionResult
# ---------------------------------------------------------------------------


class ConflictDetectionResult(BaseModel):
    """Result of automatic conflict detection between two policies."""

    __version__: str = "1.0.0"

    conflict_id: str = Field(default_factory=lambda: _new_id("CD"))
    policy_a: str = Field(default="")
    policy_b: str = Field(default="")
    conflict_type: str = Field(default="")
    conflict_severity: float = Field(default=0.0, ge=0.0, le=1.0)
    resolution_suggestion: str = Field(default="")
    conflict_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 4. PolicySimulationRun
# ---------------------------------------------------------------------------


class PolicySimulationRun(BaseModel):
    """A deterministic simulation run for a policy under test."""

    __version__: str = "1.0.0"

    simulation_id: str = Field(default_factory=lambda: _new_id("PS"))
    policy_under_test: str = Field(default="")
    simulation_scenarios: list[str] = Field(default_factory=list)
    pass_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    edge_cases_found: int = Field(default=0, ge=0)
    simulation_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 5. PolicyRollbackNode
# ---------------------------------------------------------------------------


class PolicyRollbackNode(BaseModel):
    """A node in the policy rollback graph for safe undo operations."""

    __version__: str = "1.0.0"

    node_id: str = Field(default_factory=lambda: _new_id("PR"))
    policy_version: str = Field(default="")
    parent_node_id: str = Field(default="")
    rollback_cost: float = Field(default=0.0, ge=0.0)
    is_safe_rollback: bool = Field(default=False)
    rollback_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 6. PolicyEvolutionLineage
# ---------------------------------------------------------------------------


class PolicyEvolutionLineage(BaseModel):
    """Full lineage tracking for policy evolution across all generations."""

    __version__: str = "1.0.0"

    lineage_id: str = Field(default_factory=lambda: _new_id("PL"))
    policy_chain: list[str] = Field(default_factory=list)
    evolution_steps: int = Field(default=0, ge=0)
    lineage_integrity: float = Field(default=0.0, ge=0.0, le=1.0)
    fork_points: list[str] = Field(default_factory=list)
    lineage_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 7. FormalGuardrail
# ---------------------------------------------------------------------------


class FormalGuardrail(BaseModel):
    """Formal guardrail enforcement for policy safety boundaries."""

    __version__: str = "1.0.0"

    guardrail_id: str = Field(default_factory=lambda: _new_id("FG"))
    guardrail_rules: list[str] = Field(default_factory=list)
    violations_detected: int = Field(default=0, ge=0)
    guardrail_satisfaction: float = Field(default=0.0, ge=0.0, le=1.0)
    enforcement_level: str = Field(default="warning")
    guardrail_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 8. PolicyEvolutionReport
# ---------------------------------------------------------------------------


class PolicyEvolutionReport(BaseModel):
    """Aggregate report for a full policy evolution assessment."""

    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=lambda: _new_id("RPT"))
    generated_at: datetime = Field(default_factory=_utcnow)
    safe_mutation: Optional[ProvablySafeMutation] = Field(default=None)
    constitutional_inheritance: Optional[ConstitutionalInheritance] = Field(default=None)
    conflict_detection: Optional[ConflictDetectionResult] = Field(default=None)
    policy_simulation: Optional[PolicySimulationRun] = Field(default=None)
    rollback_node: Optional[PolicyRollbackNode] = Field(default=None)
    evolution_lineage: Optional[PolicyEvolutionLineage] = Field(default=None)
    formal_guardrail: Optional[FormalGuardrail] = Field(default=None)
    overall_evolution_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
