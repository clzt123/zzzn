"""Resilience schemas — Pydantic v2 BaseModel classes for civilization resilience."""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "CVR"


def _make_id(prefix: str) -> str:
    """Generate a deterministic-looking ID from a short prefix."""
    return f"{PREFIX}-{prefix}-{uuid.uuid4().hex[:8]}"


class LongCycleSystemResilience(BaseModel):
    __version__: str = "1.0.0"
    resilience_id: str = Field(default_factory=lambda: _make_id("LC"))
    system_identifier: str = ""
    observation_period_years: int = Field(default=0)
    adaptive_capacity: float = Field(default=0.0)
    absorptive_capacity: float = Field(default=0.0)
    restorative_capacity: float = Field(default=0.0)
    perturbation_history: list[str] = Field(default_factory=list)
    long_cycle_resilience_index: float = Field(default=0.0)
    resilience_hash: str = ""


class BlackSwanPropagationForecast(BaseModel):
    __version__: str = "1.0.0"
    forecast_id: str = Field(default_factory=lambda: _make_id("BS"))
    event_type: str = ""
    origin_region: str = ""
    propagation_paths: list[str] = Field(default_factory=list)
    estimated_probability: float = Field(default=0.0)
    impact_magnitude: float = Field(default=0.0)
    cascade_depth: int = Field(default=0)
    detection_lead_time_days: int = Field(default=0)
    affected_systems: list[str] = Field(default_factory=list)
    forecast_hash: str = ""


class GlobalCascadingFailureModel(BaseModel):
    __version__: str = "1.0.0"
    model_id: str = Field(default_factory=lambda: _make_id("CF"))
    trigger_node: str = ""
    cascade_path_nodes: list[str] = Field(default_factory=list)
    failure_propagation_speed: float = Field(default=0.0)
    containment_effectiveness: float = Field(default=0.0)
    systemic_risk_score: float = Field(default=0.0)
    recovery_time_estimate_days: int = Field(default=0)
    critical_dependencies: list[str] = Field(default_factory=list)
    model_hash: str = ""


class CivilizationalStabilityIndex(BaseModel):
    __version__: str = "1.0.0"
    stability_id: str = Field(default_factory=lambda: _make_id("SI"))
    civilization_identifier: str = ""
    political_stability: float = Field(default=0.0)
    economic_stability: float = Field(default=0.0)
    social_cohesion: float = Field(default=0.0)
    institutional_resilience: float = Field(default=0.0)
    environmental_stress: float = Field(default=0.0)
    composite_stability_index: float = Field(default=0.0)
    stability_hash: str = ""


class TransGenerationalGovernanceContinuity(BaseModel):
    __version__: str = "1.0.0"
    continuity_id: str = Field(default_factory=lambda: _make_id("TG"))
    governance_lineage: list[str] = Field(default_factory=list)
    generation_count: int = Field(default=0)
    continuity_score: float = Field(default=0.0)
    policy_preservation_rate: float = Field(default=0.0)
    institutional_memory_depth_years: int = Field(default=0)
    succession_stability: float = Field(default=0.0)
    constitutional_amendments_preserved: int = Field(default=0)
    continuity_hash: str = ""


class CriticalInfrastructureStressTest(BaseModel):
    __version__: str = "1.0.0"
    stress_test_id: str = Field(default_factory=lambda: _make_id("IS"))
    infrastructure_type: str = ""
    stress_scenario: str = ""
    failure_threshold: float = Field(default=0.0)
    current_stress_level: float = Field(default=0.0)
    redundancy_available: bool = False
    time_to_failure_hours: int = Field(default=0)
    cascading_impact_score: float = Field(default=0.0)
    stress_test_hash: str = ""


class SocietalCollapseEarlyWarning(BaseModel):
    __version__: str = "1.0.0"
    warning_id: str = Field(default_factory=lambda: _make_id("EW"))
    monitored_indicators: list[str] = Field(default_factory=list)
    warning_level: str = "GREEN"
    composite_risk_score: float = Field(default=0.0)
    leading_indicator_values: dict[str, float] = Field(default_factory=dict)
    false_positive_rate: float = Field(default=0.0)
    time_to_critical_horizon_months: int = Field(default=0)
    recommended_actions: list[str] = Field(default_factory=list)
    warning_hash: str = ""


class CivilizationResilienceReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = ""
    long_cycle: Optional[LongCycleSystemResilience] = None
    black_swan: Optional[BlackSwanPropagationForecast] = None
    cascading_failure: Optional[GlobalCascadingFailureModel] = None
    stability_index: Optional[CivilizationalStabilityIndex] = None
    trans_generational: Optional[TransGenerationalGovernanceContinuity] = None
    infrastructure_stress: Optional[CriticalInfrastructureStressTest] = None
    early_warning: Optional[SocietalCollapseEarlyWarning] = None
    overall_resilience_score: float = Field(default=0.0)
    summary: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)
