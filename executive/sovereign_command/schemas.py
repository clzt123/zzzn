"""executive/sovereign_command/schemas — Pydantic v2 models for worldwide sovereign command center"""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SovereignOperationalPosture(BaseModel):
    """Current sovereign operational posture across all governed regions."""

    __version__: str = "1.0.0"

    posture_id: str = Field(default_factory=lambda: f"ESC-SOP-{uuid.uuid4().hex[:8]}")
    overall_status: str = "stable"
    regions_monitored: int = 0
    regions_degraded: int = 0
    regions_critical: int = 0
    posture_trend: str = "steady"
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class GlobalGovernanceHeatmap(BaseModel):
    """Worldwide governance heatmap showing compliance and risk distribution."""

    __version__: str = "1.0.0"

    heatmap_id: str = Field(default_factory=lambda: f"ESC-GGH-{uuid.uuid4().hex[:8]}")
    total_regions: int = 0
    high_compliance_regions: int = 0
    medium_compliance_regions: int = 0
    low_compliance_regions: int = 0
    critical_hotspots: list[str] = Field(default_factory=list)
    heatmap_score: float = 100.0


class AISovereigntyScore(BaseModel):
    """Composite AI sovereignty score across all dimensions."""

    model_config = {"protected_namespaces": ()}
    __version__: str = "1.0.0"

    score_id: str = Field(default_factory=lambda: f"ESC-AIS-{uuid.uuid4().hex[:8]}")
    data_sovereignty_pct: float = 100.0
    model_sovereignty_pct: float = 100.0
    inference_sovereignty_pct: float = 100.0
    governance_sovereignty_pct: float = 100.0
    overall_sovereignty_pct: float = 100.0
    sovereignty_trajectory: str = "stable"


class WorldwideCognitiveStability(BaseModel):
    """Assessment of worldwide cognitive stability across the enterprise neural fabric."""

    __version__: str = "1.0.0"

    stability_id: str = Field(default_factory=lambda: f"ESC-WCS-{uuid.uuid4().hex[:8]}")
    cognitive_load_score: float = 0.0
    neural_fabric_health: float = 100.0
    cross_domain_coherence_pct: float = 100.0
    semantic_conflict_count: int = 0
    stability_index: float = 100.0
    assessed_at: datetime = Field(default_factory=datetime.utcnow)


class EnterpriseNeuralIntelligenceMap(BaseModel):
    """Enterprise-wide neural intelligence map linking all cognitive domains."""

    __version__: str = "1.0.0"

    map_id: str = Field(default_factory=lambda: f"ESC-ENI-{uuid.uuid4().hex[:8]}")
    connected_domains: list[str] = Field(default_factory=list)
    active_synapses: int = 0
    intelligence_flow_rate: float = 0.0
    cross_domain_links: int = 0
    neural_map_health: float = 100.0


class SystemicRiskForecast(BaseModel):
    """Enterprise-wide systemic risk forecast aggregating all risk dimensions."""

    __version__: str = "1.0.0"

    forecast_id: str = Field(default_factory=lambda: f"ESC-SRF-{uuid.uuid4().hex[:8]}")
    systemic_risk_index: float = 0.0
    cascade_probability_pct: float = 0.0
    affected_domains: list[str] = Field(default_factory=list)
    forecast_horizon_days: int = 90
    confidence_interval: float = 95.0
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class InfrastructureResilienceIndex(BaseModel):
    """Global infrastructure resilience index with trajectory tracking."""

    __version__: str = "1.0.0"

    resilience_id: str = Field(default_factory=lambda: f"ESC-IRI-{uuid.uuid4().hex[:8]}")
    overall_resilience_pct: float = 100.0
    redundancy_score: float = 100.0
    failover_readiness_pct: float = 100.0
    recovery_time_objective_minutes: float = 0.0
    resilience_trajectory: str = "improving"
    assessed_at: datetime = Field(default_factory=datetime.utcnow)


class AutonomousReadinessTrajectory(BaseModel):
    """Projected trajectory of autonomous readiness across the enterprise."""

    __version__: str = "1.0.0"

    trajectory_id: str = Field(default_factory=lambda: f"ESC-ART-{uuid.uuid4().hex[:8]}")
    current_readiness_pct: float = 0.0
    projected_readiness_30d: float = 0.0
    projected_readiness_90d: float = 0.0
    projected_readiness_365d: float = 0.0
    acceleration_factor: float = 0.0
    trajectory_confidence_pct: float = 95.0
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class SovereignCommandReport(BaseModel):
    """Composite worldwide sovereign command center report."""

    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=lambda: f"ESC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    operational_posture: SovereignOperationalPosture | None = None
    governance_heatmap: GlobalGovernanceHeatmap | None = None
    ai_sovereignty_score: AISovereigntyScore | None = None
    cognitive_stability: WorldwideCognitiveStability | None = None
    neural_intelligence_map: EnterpriseNeuralIntelligenceMap | None = None
    systemic_risk_forecast: SystemicRiskForecast | None = None
    infrastructure_resilience: InfrastructureResilienceIndex | None = None
    autonomous_readiness_trajectory: AutonomousReadinessTrajectory | None = None
    overall_sovereign_score: float = 100.0
    summary: str = ""
