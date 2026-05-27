"""Pydantic v2 schemas for the autonomous constitutional evolution framework."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.utcnow()


def _new_id(suffix: str = "EVO") -> str:
    return f"CEV-{suffix}-{uuid4().hex[:8]}"


# ---------------------------------------------------------------------------
# 1. AutonomousConstitutionalEvolution
# ---------------------------------------------------------------------------


class AutonomousConstitutionalEvolution(BaseModel):
    """Schema for autonomous constitutional evolution across generations."""

    __version__: str = "1.0.0"

    evolution_id: str = Field(default_factory=lambda: _new_id("EVO"))
    evolution_generation: int = Field(default=0)
    mutation_events: list[str] = Field(default_factory=list)
    survival_score: float = Field(default=0.0)
    evolution_fitness: float = Field(default=0.0)


# ---------------------------------------------------------------------------
# 2. ConstitutionalMutationSimulation
# ---------------------------------------------------------------------------


class ConstitutionalMutationSimulation(BaseModel):
    """Schema for simulated constitutional mutations with rollback hashes."""

    __version__: str = "1.0.0"

    mutation_id: str = Field(default_factory=lambda: _new_id("MUT"))
    mutation_type: str = Field(default="point")
    mutation_target: str = Field(default="")
    mutation_impact_score: float = Field(default=0.0)
    rollback_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 3. ContinuityPreservingAmendment
# ---------------------------------------------------------------------------


class ContinuityPreservingAmendment(BaseModel):
    """Schema for SHA-256 signed amendments that preserve constitutional continuity."""

    __version__: str = "1.0.0"

    amendment_id: str = Field(default_factory=lambda: _new_id("AMD"))
    amendment_text: str = Field(default="")
    continuity_preserved: bool = Field(default=True)
    amendment_signature: str = Field(default="")
    generation_inherited: int = Field(default=0)


# ---------------------------------------------------------------------------
# 4. ConstitutionalSurvivalScore
# ---------------------------------------------------------------------------


class ConstitutionalSurvivalScore(BaseModel):
    """Schema for multi-factor constitutional survival scoring."""

    __version__: str = "1.0.0"

    survival_id: str = Field(default_factory=lambda: _new_id("SRV"))
    adaptive_capacity: float = Field(default=0.0)
    environmental_fit: float = Field(default=0.0)
    mutation_resilience: float = Field(default=0.0)
    overall_survival_score: float = Field(default=0.0)


# ---------------------------------------------------------------------------
# 5. AdaptiveMutationControl
# ---------------------------------------------------------------------------


class AdaptiveMutationControl(BaseModel):
    """Schema for adaptive control of constitutional mutation rates."""

    __version__: str = "1.0.0"

    control_id: str = Field(default_factory=lambda: _new_id("CTL"))
    mutation_rate: float = Field(default=0.01)
    controlled_mutations: list[str] = Field(default_factory=list)
    mutation_stability: float = Field(default=0.0)
    control_effectiveness: float = Field(default=0.0)


# ---------------------------------------------------------------------------
# 6. ConstitutionalInheritanceGraph
# ---------------------------------------------------------------------------


class ConstitutionalInheritanceGraph(BaseModel):
    """Schema for constitutional inheritance topology across generations."""

    __version__: str = "1.0.0"

    inheritance_id: str = Field(default_factory=lambda: _new_id("INH"))
    parent_constitution: str = Field(default="")
    child_constitutions: list[str] = Field(default_factory=list)
    inheritance_depth: int = Field(default=0)
    inheritance_integrity: float = Field(default=1.0)


# ---------------------------------------------------------------------------
# 7. SovereignConstitutionalReplay
# ---------------------------------------------------------------------------


class SovereignConstitutionalReplay(BaseModel):
    """Schema for deterministic constitutional replay with SHA-256 verification."""

    __version__: str = "1.0.0"

    replay_id: str = Field(default_factory=lambda: _new_id("REP"))
    original_constitution_hash: str = Field(default="")
    replay_sequence: list[str] = Field(default_factory=list)
    replay_fidelity: float = Field(default=1.0)
    replay_timestamp: datetime = Field(default_factory=_utcnow)


# ---------------------------------------------------------------------------
# 8. ConstitutionalEvolutionReport
# ---------------------------------------------------------------------------


class ConstitutionalEvolutionReport(BaseModel):
    """Aggregate report for the autonomous constitutional evolution framework."""

    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=lambda: _new_id("RPT"))
    generated_at: datetime = Field(default_factory=_utcnow)
    evolution: Optional[AutonomousConstitutionalEvolution] = Field(default=None)
    mutations: list[ConstitutionalMutationSimulation] = Field(default_factory=list)
    amendments: list[ContinuityPreservingAmendment] = Field(default_factory=list)
    survival_score: Optional[ConstitutionalSurvivalScore] = Field(default=None)
    mutation_control: Optional[AdaptiveMutationControl] = Field(default=None)
    inheritance_graph: Optional[ConstitutionalInheritanceGraph] = Field(default=None)
    replays: list[SovereignConstitutionalReplay] = Field(default_factory=list)
    overall_evolution_score: float = Field(default=0.0)
    summary: str = Field(default="")
