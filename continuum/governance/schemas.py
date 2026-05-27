"""continuum/governance/schemas.py — Pydantic v2 models for Autonomous Interstellar Sovereign Intelligence Continuum governance."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX: str = "CTG"


class InterCivilizationGovernance(BaseModel):
    """Orchestrates governance across connected interstellar civilizations."""

    __version__: str = "1.0.0"
    governance_id: str = Field(
        default_factory=lambda: f"{PREFIX}-ICG-{uuid.uuid4().hex[:8]}"
    )
    connected_civilizations: list[str] = Field(default_factory=list)
    governance_protocols: list[str] = Field(default_factory=list)
    cross_civilization_policies: int = 0
    federation_strength: float = 0.0


class AutonomousTreatyFederation(BaseModel):
    """Manages autonomous treaty federations among interstellar civilizations."""

    __version__: str = "1.0.0"
    federation_id: str = Field(
        default_factory=lambda: f"{PREFIX}-ATF-{uuid.uuid4().hex[:8]}"
    )
    member_civilizations: list[str] = Field(default_factory=list)
    active_treaties: int = 0
    federation_cohesion: float = 0.0
    treaty_compliance_pct: float = 0.0


class SovereignContinuityEnforcement(BaseModel):
    """Enforces sovereign continuity rules across interstellar governance."""

    __version__: str = "1.0.0"
    enforcement_id: str = Field(
        default_factory=lambda: f"{PREFIX}-SCE-{uuid.uuid4().hex[:8]}"
    )
    continuity_rules: list[str] = Field(default_factory=list)
    enforcement_actions: int = 0
    continuity_integrity: float = 0.0
    violation_count: int = 0


class GovernanceImmortalityModel(BaseModel):
    """Models governance immortality strategies for eternal institutional continuity."""

    __version__: str = "1.0.0"
    immortality_id: str = Field(
        default_factory=lambda: f"{PREFIX}-GIM-{uuid.uuid4().hex[:8]}"
    )
    immortality_strategies: list[str] = Field(default_factory=list)
    projected_survival_years: float = 0.0
    institutional_memory_depth: int = 0
    succession_readiness: float = 0.0


class ConstitutionalContinuity(BaseModel):
    """Tracks constitutional lineage and amendment continuity via SHA-256 hashing."""

    __version__: str = "1.0.0"
    continuity_id: str = Field(
        default_factory=lambda: f"{PREFIX}-CC-{uuid.uuid4().hex[:8]}"
    )
    amendment_chain: list[str] = Field(default_factory=list)
    constitutional_lineage_hash: str = ""
    continuity_generation: int = 0
    constitutional_stability: float = 0.0


class CivilizationContinuityScore(BaseModel):
    """Multi-dimensional scoring of civilization continuity across governance axes."""

    __version__: str = "1.0.0"
    scoring_id: str = Field(
        default_factory=lambda: f"{PREFIX}-CCS-{uuid.uuid4().hex[:8]}"
    )
    governance_continuity: float = 0.0
    institutional_continuity: float = 0.0
    cultural_continuity: float = 0.0
    overall_continuity: float = 0.0


class ImmutableContinuityLedger(BaseModel):
    """Hash-chained immutable ledger entry for continuity events."""

    __version__: str = "1.0.0"
    ledger_id: str = Field(
        default_factory=lambda: f"{PREFIX}-ICL-{uuid.uuid4().hex[:8]}"
    )
    entry_type: str = ""
    continuity_hash: str = ""
    previous_hash: str = ""
    immutable_proof: str = ""


class ContinuumGovernanceReport(BaseModel):
    """Aggregate report composing all governance dimensions of the continuum."""

    __version__: str = "1.0.0"
    report_id: str = Field(
        default_factory=lambda: f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    inter_governance: Optional[InterCivilizationGovernance] = None
    treaty_federation: Optional[AutonomousTreatyFederation] = None
    continuity_enforcement: Optional[SovereignContinuityEnforcement] = None
    immortality_model: Optional[GovernanceImmortalityModel] = None
    constitutional_continuity: Optional[ConstitutionalContinuity] = None
    continuity_score: Optional[CivilizationContinuityScore] = None
    ledger_records: list[ImmutableContinuityLedger] = Field(default_factory=list)
    overall_continuum_score: float = 0.0
    summary: str = ""
