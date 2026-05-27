"""executive/operational_command/schemas — Pydantic v2 schemas for Phase 11 Batch G (EOC)"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class LiveOperationalCommandCenter(BaseModel):
    """Live operational command center status."""

    __version__: str = "1.0.0"
    command_id: str = "EOC-LC-default"
    live_status: str = "OPERATIONAL"
    active_alerts: int = Field(default=0, ge=0)
    command_center_hash: str = ""
    operational_uptime_pct: float = Field(default=1.0, ge=0.0, le=1.0)
    monitored_factories: list[str] = Field(default_factory=list)


class FactoryConvergenceMap(BaseModel):
    """Factory convergence mapping."""

    __version__: str = "1.0.0"
    map_id: str = "EOC-FC-default"
    converging_factories: int = Field(default=0, ge=0)
    divergence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    convergence_timeline: list[str] = Field(default_factory=list)
    convergence_map_hash: str = ""


class ProductionTruthDashboard(BaseModel):
    """Production truth dashboard."""

    __version__: str = "1.0.0"
    dashboard_id: str = "EOC-PT-default"
    truth_indicators: list[str] = Field(default_factory=list)
    production_truth_score: float = Field(default=1.0, ge=0.0, le=1.0)
    dashboard_hash: str = ""
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class OperatorInterventionMatrix(BaseModel):
    """Operator intervention matrix."""

    __version__: str = "1.0.0"
    matrix_id: str = "EOC-OI-default"
    intervention_hotspots: int = Field(default=0, ge=0)
    matrix_coverage: float = Field(default=1.0, ge=0.0, le=1.0)
    intervention_severity_levels: list[str] = Field(default_factory=list)
    matrix_hash: str = ""


class LiveRiskPosture(BaseModel):
    """Live risk posture assessment."""

    __version__: str = "1.0.0"
    posture_id: str = "EOC-LR-default"
    current_risk_level: str = "LOW"
    risk_indicators: list[str] = Field(default_factory=list)
    risk_posture_score: float = Field(default=1.0, ge=0.0, le=1.0)
    posture_timestamp: datetime = Field(default_factory=datetime.utcnow)
    posture_hash: str = ""


class AdaptationGovernanceAtlas(BaseModel):
    """Adaptation governance atlas."""

    __version__: str = "1.0.0"
    atlas_id: str = "EOC-AG-default"
    adaptation_zones: list[str] = Field(default_factory=list)
    governance_coverage: float = Field(default=1.0, ge=0.0, le=1.0)
    atlas_hash: str = ""
    adaptation_readiness: float = Field(default=1.0, ge=0.0, le=1.0)


class BusinessValueHeatmap(BaseModel):
    """Business value heatmap."""

    __version__: str = "1.0.0"
    heatmap_id: str = "EOC-BV-default"
    value_zones: list[str] = Field(default_factory=list)
    heatmap_intensity: float = Field(default=1.0, ge=0.0, le=1.0)
    value_distribution: float = Field(default=1.0, ge=0.0, le=1.0)
    heatmap_hash: str = ""
    tenant_id: str = "default"


class OperationalAutonomyReadiness(BaseModel):
    """Operational autonomy readiness assessment."""

    __version__: str = "1.0.0"
    readiness_id: str = "EOC-OA-default"
    autonomy_level: str = "SUPERVISED"
    readiness_score: float = Field(default=1.0, ge=0.0, le=1.0)
    autonomy_blockers: list[str] = Field(default_factory=list)
    readiness_assessed_at: datetime = Field(default_factory=datetime.utcnow)
    autonomy_hash: str = ""


class OperationalCommandReport(BaseModel):
    """Complete operational command report."""

    __version__: str = "1.0.0"
    report_id: str = "EOC-default"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    live_operational_command_center: Optional[LiveOperationalCommandCenter] = None
    factory_convergence_map: Optional[FactoryConvergenceMap] = None
    production_truth_dashboard: Optional[ProductionTruthDashboard] = None
    operator_intervention_matrix: Optional[OperatorInterventionMatrix] = None
    live_risk_posture: Optional[LiveRiskPosture] = None
    adaptation_governance_atlas: Optional[AdaptationGovernanceAtlas] = None
    business_value_heatmap: Optional[BusinessValueHeatmap] = None
    operational_autonomy_readiness: Optional[OperationalAutonomyReadiness] = None
    overall_command_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = ""
