"""risk/predictive/schemas — typed schemas for predictive risk engine"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CascadingEnterpriseRisk(BaseModel):
    """Cascading enterprise risk prediction across domains."""

    risk_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    source_domain: str = ""
    cascade_path: list[list[str]] = Field(default_factory=list)
    probability_of_cascade: float = Field(default=0.0, ge=0.0, le=100.0)
    estimated_blast_radius: int = 0
    mitigation_options: list[str] = Field(default_factory=list)


class RegionalInstabilityForecast(BaseModel):
    """Regional instability forecast."""

    forecast_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    region_id: str = ""
    instability_score: float = Field(default=0.0, ge=0.0, le=100.0)
    contributing_factors: list[str] = Field(default_factory=list)
    forecast_horizon_hours: int = 24
    confidence_interval: tuple[float, float] = (0.0, 100.0)


class VendorDependencyRisk(BaseModel):
    """Vendor dependency risk assessment."""

    risk_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    vendor_name: str = ""
    dependency_depth: int = 0
    single_point_of_failure: bool = False
    risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    alternative_vendors: list[str] = Field(default_factory=list)


class GovernanceDriftRisk(BaseModel):
    """Governance drift risk detection."""

    risk_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    policy_area: str = ""
    drift_magnitude: float = Field(default=0.0, ge=0.0, le=100.0)
    drift_direction: Literal["tightening", "loosening", "stable"] = "stable"
    compliance_gap_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    remediation_cost_estimate: float = 0.0


class OperationalSaturationForecast(BaseModel):
    """Operational saturation forecast."""

    forecast_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    resource_type: str = ""
    current_utilization_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    projected_saturation_date: str = ""
    headroom_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    scaling_recommendation: str = ""


class ReliabilityCollapsePrediction(BaseModel):
    """Reliability collapse prediction."""

    prediction_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    system_component: str = ""
    collapse_probability: float = Field(default=0.0, ge=0.0, le=100.0)
    leading_indicators: list[str] = Field(default_factory=list)
    time_to_collapse_hours: float = 0.0
    preventive_actions: list[str] = Field(default_factory=list)


class EnterpriseRiskReport(BaseModel):
    """Complete enterprise predictive risk report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    cascading_risks: list[CascadingEnterpriseRisk] = Field(default_factory=list)
    instability_forecasts: list[RegionalInstabilityForecast] = Field(default_factory=list)
    vendor_risks: list[VendorDependencyRisk] = Field(default_factory=list)
    governance_drifts: list[GovernanceDriftRisk] = Field(default_factory=list)
    saturation_forecasts: list[OperationalSaturationForecast] = Field(default_factory=list)
    collapse_predictions: list[ReliabilityCollapsePrediction] = Field(default_factory=list)
    overall_risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    summary: str = ""
