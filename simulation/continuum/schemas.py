"""simulation/continuum/schemas — typed schemas for continuum simulation framework"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "SIMX"


def _new_id(suffix: str) -> str:
    return f"{PREFIX}-{suffix}-{uuid.uuid4().hex[:8]}"


# ---------------------------------------------------------------------------
# Schema 1: CivilizationContinuityReplay
# ---------------------------------------------------------------------------


class CivilizationContinuityReplay(BaseModel):
    """Deterministic continuity replay with snapshot verification."""

    __version__: str = "1.0.0"

    replay_id: str = Field(default_factory=lambda: _new_id("CCR"))
    continuity_snapshot_hash: str = ""
    replay_sequence: list[str] = Field(default_factory=list)
    replay_integrity: float = Field(default=100.0, ge=0.0, le=100.0)
    replay_verified: bool = False


# ---------------------------------------------------------------------------
# Schema 2: ConstitutionalFutureReplay
# ---------------------------------------------------------------------------


class ConstitutionalFutureReplay(BaseModel):
    """Future trajectory replay with branching factor."""

    __version__: str = "1.0.0"

    replay_id: str = Field(default_factory=lambda: _new_id("CFR"))
    future_scenario: str = ""
    constitutional_trajectory: list[str] = Field(default_factory=list)
    branching_factor: int = Field(default=1, ge=1)
    future_replay_fidelity: float = Field(default=100.0, ge=0.0, le=100.0)


# ---------------------------------------------------------------------------
# Schema 3: EcosystemSurvivabilitySimulation
# ---------------------------------------------------------------------------


class EcosystemSurvivabilitySimulation(BaseModel):
    """Survivability simulation with probability trajectory."""

    __version__: str = "1.0.0"

    simulation_id: str = Field(default_factory=lambda: _new_id("ESS"))
    ecosystem_config: dict = Field(default_factory=dict)
    survivability_trajectory: list[str] = Field(default_factory=list)
    simulation_steps: int = Field(default=0, ge=0)
    survival_probability: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 4: GovernanceImmortalitySimulation
# ---------------------------------------------------------------------------


class GovernanceImmortalitySimulation(BaseModel):
    """Governance immortality timeline simulation."""

    __version__: str = "1.0.0"

    simulation_id: str = Field(default_factory=lambda: _new_id("GIS"))
    governance_model: str = ""
    immortality_timeline: list[str] = Field(default_factory=list)
    institutional_decay_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    immortality_score: float = Field(default=0.0, ge=0.0, le=100.0)


# ---------------------------------------------------------------------------
# Schema 5: LongHorizonDeterministicReplay
# ---------------------------------------------------------------------------


class LongHorizonDeterministicReplay(BaseModel):
    """Long-horizon deterministic replay with verified determinism."""

    __version__: str = "1.0.0"

    replay_id: str = Field(default_factory=lambda: _new_id("LHR"))
    horizon_years: float = Field(default=0.0, ge=0.0)
    replay_state_hash: str = ""
    determinism_verified: bool = False
    horizon_fidelity: float = Field(default=100.0, ge=0.0, le=100.0)


# ---------------------------------------------------------------------------
# Schema 6: ExistentialStressTest
# ---------------------------------------------------------------------------


class ExistentialStressTest(BaseModel):
    """Existential stress test with breaking point detection."""

    __version__: str = "1.0.0"

    stress_id: str = Field(default_factory=lambda: _new_id("EST"))
    stress_scenarios: list[str] = Field(default_factory=list)
    breaking_point_detected: bool = False
    recovery_potential: float = Field(default=0.0, ge=0.0, le=1.0)
    stress_resilience: float = Field(default=0.0, ge=0.0, le=100.0)


# ---------------------------------------------------------------------------
# Schema 7: ContinuityResilienceScore
# ---------------------------------------------------------------------------


class ContinuityResilienceScore(BaseModel):
    """Multi-dimensional continuity resilience score."""

    __version__: str = "1.0.0"

    resilience_id: str = Field(default_factory=lambda: _new_id("CRS"))
    continuity_strength: float = Field(default=0.0, ge=0.0, le=1.0)
    adaptation_speed: float = Field(default=0.0, ge=0.0, le=1.0)
    recovery_capacity: float = Field(default=0.0, ge=0.0, le=1.0)
    overall_continuity_resilience: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 8: ContinuumSimulationReport
# ---------------------------------------------------------------------------


class ContinuumSimulationReport(BaseModel):
    """Complete continuum simulation report composing all component results."""

    __version__: str = "1.0.0"

    report_id: str = Field(
        default_factory=lambda: (
            f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
        )
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    continuity_replays: list[CivilizationContinuityReplay] = Field(default_factory=list)
    constitutional_replays: list[ConstitutionalFutureReplay] = Field(default_factory=list)
    ecosystem_simulations: list[EcosystemSurvivabilitySimulation] = Field(default_factory=list)
    immortality_simulations: list[GovernanceImmortalitySimulation] = Field(default_factory=list)
    horizon_replays: list[LongHorizonDeterministicReplay] = Field(default_factory=list)
    stress_tests: list[ExistentialStressTest] = Field(default_factory=list)
    resilience_score: Optional[ContinuityResilienceScore] = None
    overall_simulation_score: float = Field(default=0.0, ge=0.0, le=100.0)
    summary: str = ""
