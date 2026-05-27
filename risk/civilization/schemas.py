"""risk/civilization/schemas ??typed schemas for civilization risk engine"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CivilizationCollapsePrediction(BaseModel):
    """Prediction of civilization-level collapse risk from leading indicators."""

    prediction_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    collapse_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    leading_indicators: list[str] = Field(default_factory=list)
    cascade_triggers: list[str] = Field(default_factory=list)
    estimated_timeline_days: int = 0
    mitigation_window_open: bool = True
    severity_index: float = Field(default=0.0, ge=0.0, le=100.0)


class GovernanceFragmentationDetection(BaseModel):
    """Detection of governance fragmentation across monitored regions."""

    detection_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    monitored_regions: int = 0
    fragmentation_index: float = Field(default=0.0, ge=0.0, le=100.0)
    conflicting_policies: int = 0
    cohesion_score: float = Field(default=100.0, ge=0.0, le=100.0)
    fragmentation_trend: str = "stable"
    detected_at: datetime = Field(default_factory=datetime.utcnow)


class IntelligenceMonocultureDetection(BaseModel):
    """Detection of intelligence monoculture and diversity deficits."""

    monoculture_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    analyzed_models: int = 0
    diversity_deficit_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    monoculture_risk: str = "low"
    affected_domains: list[str] = Field(default_factory=list)
    corrective_actions: list[str] = Field(default_factory=list)


class EcosystemInstabilityForecast(BaseModel):
    """Forecast of ecosystem instability with resilience buffer."""

    forecast_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    ecosystem_ref: str = ""
    instability_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    vulnerable_components: list[str] = Field(default_factory=list)
    forecast_horizon_days: int = 90
    resilience_buffer_pct: float = Field(default=100.0, ge=0.0, le=100.0)


class SovereignConflictProbability(BaseModel):
    """Estimated probability of conflict between sovereign regions."""

    conflict_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    region_pair: list[str] = Field(default_factory=list)
    conflict_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    disputed_issues: list[str] = Field(default_factory=list)
    mediation_possible: bool = True
    escalation_risk: str = "low"


class RegulatoryCivilizationDivergence(BaseModel):
    """Measurement of regulatory divergence between jurisdictions."""

    divergence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    jurisdiction_a: str = ""
    jurisdiction_b: str = ""
    divergence_index: float = Field(default=0.0, ge=0.0, le=100.0)
    divergent_regulations: list[str] = Field(default_factory=list)
    harmonization_feasibility: float = Field(default=100.0, ge=0.0, le=100.0)


class ExistentialOperationalRisk(BaseModel):
    """Existential operational risk assessment with survival probability."""

    risk_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    risk_category: str = ""
    existential_threat_score: float = Field(default=0.0, ge=0.0, le=100.0)
    affected_civilization_layers: list[str] = Field(default_factory=list)
    survival_probability: float = Field(default=100.0, ge=0.0, le=100.0)
    contingency_plans: list[str] = Field(default_factory=list)


class CivilizationRiskReport(BaseModel):
    """Complete civilization risk report aggregating all risk dimensions."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    collapse_predictions: list = Field(default_factory=list)
    fragmentation_detections: list = Field(default_factory=list)
    monoculture_detections: list = Field(default_factory=list)
    instability_forecasts: list = Field(default_factory=list)
    conflict_probabilities: list = Field(default_factory=list)
    divergences: list = Field(default_factory=list)
    existential_risks: list = Field(default_factory=list)
    overall_risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    civilization_resilience_score: float = Field(default=100.0, ge=0.0, le=100.0)
    summary: str = ""
