"""risk/transcendent/schemas — typed schemas for transcendent risk engine"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TranscendentCollapsePrediction(BaseModel):
    """Prediction of transcendent civilization-tier collapse."""

    collapse_id: str
    __version__: str = "1.0.0"
    collapse_indicators: list[str] = Field(default_factory=list)
    collapse_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    collapse_horizon_years: float = Field(default=100.0, ge=0.0)
    early_warning_count: int = Field(default=0, ge=0)


class IrreversibleGovernanceEntropy(BaseModel):
    """Detection of irreversible governance entropy at transcendent scale."""

    entropy_id: str
    __version__: str = "1.0.0"
    entropy_sources: list[str] = Field(default_factory=list)
    entropy_accumulation_rate: float = Field(default=0.0, ge=0.0, le=100.0)
    irreversibility_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    entropy_detected_at: datetime = Field(default_factory=datetime.utcnow)


class MetaEcosystemInstabilityForecast(BaseModel):
    """Forecast of meta-ecosystem instability across intelligence domains."""

    forecast_id: str
    __version__: str = "1.0.0"
    instability_drivers: list[str] = Field(default_factory=list)
    instability_index: float = Field(default=0.0, ge=0.0, le=100.0)
    forecast_horizon_months: float = Field(default=24.0, ge=0.0)
    stability_margin: float = Field(default=100.0, ge=0.0, le=100.0)


class SupraIntelligenceFragmentation(BaseModel):
    """Analysis of supra-intelligence fragmentation across domains."""

    fragmentation_id: str
    __version__: str = "1.0.0"
    fragmented_domains: list[str] = Field(default_factory=list)
    fragmentation_severity: float = Field(default=0.0, ge=0.0, le=100.0)
    reintegration_possible: bool = True
    fragmentation_signature: str = ""


class ConstitutionalExtinctionRisk(BaseModel):
    """Assessment of constitutional-level extinction risk vectors."""

    extinction_id: str
    __version__: str = "1.0.0"
    extinction_scenarios: list[str] = Field(default_factory=list)
    extinction_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    survival_horizon_years: float = Field(default=500.0, ge=0.0)
    mitigation_effectiveness: float = Field(default=0.0, ge=0.0, le=100.0)


class ExistentialContinuityScore(BaseModel):
    """Multi-dimensional scoring of existential continuity across civilization epochs."""

    continuity_id: str
    __version__: str = "1.0.0"
    resilience_capacity: float = Field(default=0.0, ge=0.0, le=100.0)
    adaptation_potential: float = Field(default=0.0, ge=0.0, le=100.0)
    governance_endurance: float = Field(default=0.0, ge=0.0, le=100.0)
    overall_existential_score: float = Field(default=0.0, ge=0.0, le=100.0)


class CivilizationSurvivabilityForecast(BaseModel):
    """Long-range forecast of civilization survivability under transcendent conditions."""

    survivability_id: str
    __version__: str = "1.0.0"
    survivability_factors: list[str] = Field(default_factory=list)
    survivability_index: float = Field(default=0.0, ge=0.0, le=100.0)
    long_term_trajectory: str = "stable"
    forecast_confidence: float = Field(default=50.0, ge=0.0, le=100.0)


class TranscendentRiskReport(BaseModel):
    """Complete transcendent risk report aggregating all seven risk dimensions."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    collapse_prediction: Optional[TranscendentCollapsePrediction] = None
    governance_entropy: Optional[IrreversibleGovernanceEntropy] = None
    instability_forecast: Optional[MetaEcosystemInstabilityForecast] = None
    fragmentation: Optional[SupraIntelligenceFragmentation] = None
    extinction_risk: Optional[ConstitutionalExtinctionRisk] = None
    continuity_score: Optional[ExistentialContinuityScore] = None
    survivability_forecast: Optional[CivilizationSurvivabilityForecast] = None
    overall_transcendent_risk: float = Field(default=0.0, ge=0.0, le=100.0)
    summary: str = ""
