"""simulation/civilization/schemas ??typed schemas for civilization simulation framework"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CivilizationReplay(BaseModel):
    """Civilization-level deterministic replay record."""

    replay_id: str
    scenario_name: str = ""
    civilization_state_snapshot: str = ""
    replay_seed: int = 0
    deterministic_hash: str = ""
    replay_timestamp: datetime = Field(default_factory=datetime.utcnow)
    immutable_manifest: str = ""
    replay_fidelity_pct: float = Field(default=100.0, ge=0.0, le=100.0)


class GovernanceFutureSimulation(BaseModel):
    """Governance future projection simulation record."""

    simulation_id: str
    governance_model: str = ""
    simulated_period_days: int = 0
    projected_outcomes: list[dict[str, Any]] = Field(default_factory=list)
    simulation_confidence: float = Field(default=100.0, ge=0.0, le=100.0)
    branching_scenarios: int = 0
    deterministic_hash: str = ""


class EcosystemEvolutionSimulation(BaseModel):
    """Ecosystem evolution simulation record with diversity trajectory."""

    simulation_id: str
    ecosystem_config: dict[str, Any] = Field(default_factory=dict)
    evolution_steps: int = 0
    emergent_behaviors: list[str] = Field(default_factory=list)
    diversity_trajectory: list[float] = Field(default_factory=list)
    final_equilibrium_score: float = Field(default=0.0, ge=0.0, le=1.0)
    simulation_hash: str = ""


class ConstitutionalMutationReplay(BaseModel):
    """Constitutional mutation replay record with consistency check."""

    replay_id: str
    original_constitution_hash: str = ""
    mutation_sequence: list[str] = Field(default_factory=list)
    replay_consistency: float = Field(default=100.0, ge=0.0, le=100.0)
    mutation_impact_score: float = Field(default=0.0, ge=0.0, le=1.0)
    replayed_at: datetime = Field(default_factory=datetime.utcnow)


class SovereigntyStressTest(BaseModel):
    """Sovereignty stress test record with breaking point detection."""

    test_id: str
    stress_scenarios: list[str] = Field(default_factory=list)
    resilience_under_stress: float = Field(default=100.0, ge=0.0, le=100.0)
    breaking_points: list[dict[str, Any]] = Field(default_factory=list)
    recovery_capability: float = Field(default=0.0, ge=0.0, le=1.0)
    test_hash: str = ""


class CivilizationResilienceScore(BaseModel):
    """Multi-dimensional civilization resilience scoring record."""

    score_id: str
    resilience_dimensions: dict[str, float] = Field(default_factory=dict)
    overall_resilience: float = Field(default=0.0, ge=0.0, le=1.0)
    stress_tolerance: float = Field(default=0.0, ge=0.0, le=1.0)
    adaptation_speed: float = Field(default=0.0, ge=0.0, le=1.0)
    scoring_model_hash: str = ""


class CivilizationTimelineReplay(BaseModel):
    """Civilization timeline replay with integrity hashing."""

    timeline_id: str
    start_epoch: str = ""
    end_epoch: str = ""
    timeline_events: list[dict[str, Any]] = Field(default_factory=list)
    timeline_integrity_hash: str = ""
    branching_points: int = 0
    divergence_index: float = Field(default=0.0, ge=0.0, le=1.0)


class CivilizationSimulationReport(BaseModel):
    """Complete civilization simulation report composing all component results."""

    report_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    replays: list[CivilizationReplay] = Field(default_factory=list)
    governance_simulations: list[GovernanceFutureSimulation] = Field(default_factory=list)
    ecosystem_simulations: list[EcosystemEvolutionSimulation] = Field(default_factory=list)
    mutation_replays: list[ConstitutionalMutationReplay] = Field(default_factory=list)
    stress_tests: list[SovereigntyStressTest] = Field(default_factory=list)
    resilience_scores: list[CivilizationResilienceScore] = Field(default_factory=list)
    timeline_replays: list[CivilizationTimelineReplay] = Field(default_factory=list)
    overall_simulation_score: float = Field(default=0.0, ge=0.0, le=100.0)
    summary: str = ""
