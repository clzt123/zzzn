"""risk/global_cognitive/schemas — typed schemas for global cognitive risk engine"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class WorldwideOperationalRisk(BaseModel):
    """Worldwide operational risk assessment across sovereign regions."""

    risk_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    sovereign_risk_index: float = Field(default=0.0, ge=0.0, le=100.0)
    affected_regions: list[str] = Field(default_factory=list)
    risk_categories: list[str] = Field(default_factory=list)
    total_exposure_millions: float = 0.0
    regional_breakdown: dict[str, float] = Field(default_factory=dict)


class SovereignInstabilityForecast(BaseModel):
    """Sovereign instability forecast using weighted indicators."""

    forecast_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    sovereign_region: str = ""
    instability_score: float = Field(default=0.0, ge=0.0, le=100.0)
    contributing_factors: list[str] = Field(default_factory=list)
    forecast_horizon_hours: int = 24
    confidence_interval: tuple[float, float] = (0.0, 100.0)
    indicator_weights: dict[str, float] = Field(default_factory=dict)


class RegulatoryDriftPrediction(BaseModel):
    """Regulatory drift prediction across jurisdictions."""

    prediction_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    jurisdiction: str = ""
    drift_magnitude: float = Field(default=0.0, ge=0.0, le=100.0)
    drift_direction: Literal["tightening", "loosening", "stable"] = "stable"
    regulatory_gap_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    affected_statutes: list[str] = Field(default_factory=list)
    projected_regulatory_cost: float = 0.0


class AIGovernanceCollapseDetection(BaseModel):
    """AI governance collapse risk detection."""

    detection_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    governance_stability_score: float = Field(default=100.0, ge=0.0, le=100.0)
    collapse_triggers: list[str] = Field(default_factory=list)
    at_risk_frameworks: list[str] = Field(default_factory=list)
    time_to_collapse_days: float = 0.0
    recommended_safeguards: list[str] = Field(default_factory=list)


class EnterpriseSystemicRisk(BaseModel):
    """Enterprise-wide systemic risk with correlation chains."""

    risk_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    systemic_failure_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    correlation_chains: list[list[str]] = Field(default_factory=list)
    critical_nodes: list[str] = Field(default_factory=list)
    interconnectedness_score: float = Field(default=0.0, ge=0.0, le=100.0)
    contagion_vector_count: int = 0


class GeopoliticalDependencyModel(BaseModel):
    """Geopolitical dependency model and risk implications."""

    model_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    source_region: str = ""
    dependency_graph: dict[str, list[str]] = Field(default_factory=dict)
    risk_exposure_score: float = Field(default=0.0, ge=0.0, le=100.0)
    critical_dependencies: list[str] = Field(default_factory=list)
    diversification_index: float = Field(default=0.0, ge=0.0, le=100.0)


class MitigationStrategyGraph(BaseModel):
    """Mitigation strategy graph built from risk assessments."""

    graph_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    nodes: list[str] = Field(default_factory=list)
    edges: list[tuple[str, str]] = Field(default_factory=list)
    strategy_paths: list[list[str]] = Field(default_factory=list)
    cost_estimates: dict[str, float] = Field(default_factory=dict)
    coverage_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class GlobalCognitiveRiskReport(BaseModel):
    """Complete global cognitive risk report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    operational_risk_data: list[WorldwideOperationalRisk] = Field(default_factory=list)
    instability_data: list[SovereignInstabilityForecast] = Field(default_factory=list)
    regulatory_drift_data: list[RegulatoryDriftPrediction] = Field(default_factory=list)
    governance_collapse_data: list[AIGovernanceCollapseDetection] = Field(default_factory=list)
    systemic_risk_data: list[EnterpriseSystemicRisk] = Field(default_factory=list)
    geopolitical_data: list[GeopoliticalDependencyModel] = Field(default_factory=list)
    mitigation_data: list[MitigationStrategyGraph] = Field(default_factory=list)
    overall_risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    summary: str = ""
