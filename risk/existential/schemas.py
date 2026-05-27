"""risk/existential/schemas — typed schemas for existential risk engine"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ExistentialGovernanceInstability(BaseModel):
    """Detected instability in existential governance frameworks."""

    instability_id: str
    __version__: str = "1.0.0"
    instability_sources: list[str] = Field(default_factory=list)
    instability_index: float = Field(default=0.0, ge=0.0, le=100.0)
    cascade_risk: float = Field(default=0.0, ge=0.0, le=100.0)
    detected_at: datetime = Field(default_factory=datetime.utcnow)


class CivilizationExtinctionForecast(BaseModel):
    """Probabilistic civilization extinction forecast over a time horizon."""

    extinction_id: str
    __version__: str = "1.0.0"
    extinction_scenarios: list[str] = Field(default_factory=list)
    extinction_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    time_horizon_years: float = Field(default=100.0, ge=0.0)
    survival_probability: float = Field(default=100.0, ge=0.0, le=100.0)


class SupraIntelligenceCollapsePrediction(BaseModel):
    """Prediction of supra-intelligence infrastructure collapse."""

    collapse_id: str
    __version__: str = "1.0.0"
    collapse_indicators: list[str] = Field(default_factory=list)
    collapse_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    collapse_timeline_months: float = Field(default=12.0, ge=0.0)
    early_warning_signals: int = Field(default=0, ge=0)


class EcosystemMonocultureRisk(BaseModel):
    """Risk from ecosystem monoculture in intelligence systems."""

    monoculture_id: str
    __version__: str = "1.0.0"
    dominant_intelligence_type: str = ""
    diversity_index: float = Field(default=0.0, ge=0.0, le=1.0)
    monoculture_vulnerability: float = Field(default=0.0, ge=0.0, le=100.0)
    mitigation_options: list[str] = Field(default_factory=list)


class ConstitutionalEntropyAnalysis(BaseModel):
    """Analysis of constitutional entropy and irreversibility thresholds."""

    entropy_id: str
    __version__: str = "1.0.0"
    entropy_sources: list[str] = Field(default_factory=list)
    entropy_rate: float = Field(default=0.0, ge=0.0, le=100.0)
    entropy_acceleration: float = Field(default=0.0, ge=0.0, le=100.0)
    irreversibility_threshold: float = Field(default=50.0, ge=0.0, le=100.0)


class IrreversibleGovernanceDrift(BaseModel):
    """Detection of irreversible governance drift vectors."""

    drift_id: str
    __version__: str = "1.0.0"
    drift_vector: list[str] = Field(default_factory=list)
    drift_magnitude: float = Field(default=0.0, ge=0.0, le=100.0)
    recovery_possible: bool = True
    drift_detected_at: datetime = Field(default_factory=datetime.utcnow)


class CivilizationSurvivabilityScore(BaseModel):
    """Multi-dimensional assessment of civilization survivability."""

    survivability_id: str
    __version__: str = "1.0.0"
    adaptive_capacity: float = Field(default=0.0, ge=0.0, le=100.0)
    resource_resilience: float = Field(default=0.0, ge=0.0, le=100.0)
    governance_adaptability: float = Field(default=0.0, ge=0.0, le=100.0)
    overall_survivability: float = Field(default=0.0, ge=0.0, le=100.0)


class ExistentialRiskReport(BaseModel):
    """Complete existential risk report aggregating all eight risk dimensions."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    instability: Optional[ExistentialGovernanceInstability] = None
    extinction_forecast: Optional[CivilizationExtinctionForecast] = None
    collapse_prediction: Optional[SupraIntelligenceCollapsePrediction] = None
    monoculture_risk: Optional[EcosystemMonocultureRisk] = None
    entropy_analysis: Optional[ConstitutionalEntropyAnalysis] = None
    drift: Optional[IrreversibleGovernanceDrift] = None
    survivability_score: Optional[CivilizationSurvivabilityScore] = None
    overall_existential_risk: float = Field(default=0.0, ge=0.0, le=100.0)
    summary: str = ""
