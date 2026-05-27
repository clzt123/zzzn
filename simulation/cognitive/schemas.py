"""simulation/cognitive/schemas — typed schemas for cognitive simulation framework"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class EnterpriseReplay(BaseModel):
    """Enterprise-level cognitive replay record."""

    replay_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    original_report_id: str = ""
    seed: int = 0
    deterministic: bool = False
    inputs_snapshot: dict = Field(default_factory=dict)
    outputs_match: bool = True
    divergence_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class PolicyReplay(BaseModel):
    """Policy cognitive replay record."""

    replay_id: str
    __version__: str = "1.0.0"

    original_policy_id: str = ""
    seed: int = 0
    reasoning_output: str = ""
    reasoning_match: bool = True


class RegionReplay(BaseModel):
    """Region cognitive replay record."""

    replay_id: str
    __version__: str = "1.0.0"

    original_region_id: str = ""
    seed: int = 0
    health_score_original: float = 0.0
    health_score_replayed: float = 0.0
    score_match: bool = True


class IncidentReplay(BaseModel):
    """Incident cognitive replay record."""

    replay_id: str
    __version__: str = "1.0.0"

    original_incident_id: str = ""
    seed: int = 0
    priority_original: float = 0.0
    priority_replayed: float = 0.0
    priority_match: bool = True


class GovernanceReplay(BaseModel):
    """Governance cognitive replay record."""

    replay_id: str
    __version__: str = "1.0.0"

    original_policy_id: str = ""
    seed: int = 0
    compliance_result_original: str = ""
    compliance_result_replayed: str = ""
    compliance_match: bool = True


class StrategyReplay(BaseModel):
    """Strategy cognitive replay record."""

    replay_id: str
    __version__: str = "1.0.0"

    original_strategy_id: str = ""
    seed: int = 0
    recommendation_original: str = ""
    recommendation_replayed: str = ""
    recommendation_match: bool = True


class CognitiveSimulationReport(BaseModel):
    """Complete cognitive simulation report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    enterprise_replays: list[EnterpriseReplay] = Field(default_factory=list)
    policy_replays: list[PolicyReplay] = Field(default_factory=list)
    region_replays: list[RegionReplay] = Field(default_factory=list)
    incident_replays: list[IncidentReplay] = Field(default_factory=list)
    governance_replays: list[GovernanceReplay] = Field(default_factory=list)
    strategy_replays: list[StrategyReplay] = Field(default_factory=list)
    summary: str = ""
    overall_determinism_pct: float = Field(default=100.0, ge=0.0, le=100.0)
