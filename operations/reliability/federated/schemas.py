"""schemas — federated reliability intelligence data models"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class GlobalReliabilityScore(BaseModel):
    """Global composite reliability score across all regions."""

    __version__: str = "1.0.0"
    score_id: str = Field(
        default_factory=lambda: f"GRS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    score: float = Field(default=0.0, ge=0, le=100)
    regions_assessed: int = 0
    composite_weight: float = Field(default=0.5, ge=0, le=1)
    trend: Literal["improving", "stable", "declining"] = "stable"
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class RegionRiskMatrix(BaseModel):
    """Risk assessment matrix for a specific region."""

    __version__: str = "1.0.0"
    matrix_id: str = Field(
        default_factory=lambda: f"RRM-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    region_id: str
    risk_dimensions: dict[str, float] = Field(default_factory=dict)
    overall_risk_score: float = Field(ge=0, le=1)
    risk_level: Literal["low", "medium", "high", "critical"] = "low"


class PropagationRisk(BaseModel):
    """Risk of failure propagation from a source region to others."""

    __version__: str = "1.0.0"
    propagation_id: str = Field(
        default_factory=lambda: f"PRP-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    source_region: str
    at_risk_regions: list[str] = Field(default_factory=list)
    propagation_probability: float = Field(ge=0, le=1)
    dependency_graph: dict[str, list[str]] = Field(default_factory=dict)
    estimated_impact_scope: int = 0


class FederationHealthIndex(BaseModel):
    """Overall health index for the entire federation."""

    __version__: str = "1.0.0"
    index_id: str = Field(
        default_factory=lambda: f"FHI-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    overall_health_score: float = Field(ge=0, le=100)
    region_scores: dict[str, float] = Field(default_factory=dict)
    factory_cluster_scores: dict[str, float] = Field(default_factory=dict)
    degradation_count: int = 0
    healthy: bool = True


class CrossRegionReliabilityScore(BaseModel):
    """Reliability score for cross-region communication between a pair of regions."""

    __version__: str = "1.0.0"
    score_id: str = Field(
        default_factory=lambda: f"CRR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    region_pair: list[str] = Field(default_factory=list, min_length=2, max_length=2)
    cross_region_score: float = Field(ge=0, le=100)
    sync_health: float = Field(ge=0, le=100)
    failover_readiness: float = Field(ge=0, le=100)


class FactoryClusterHealth(BaseModel):
    """Health assessment for a factory cluster."""

    __version__: str = "1.0.0"
    cluster_id: str = Field(
        default_factory=lambda: f"FCH-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    factory_ids: list[str] = Field(default_factory=list)
    cluster_score: float = Field(ge=0, le=100)
    member_scores: dict[str, float] = Field(default_factory=dict)
    worst_performer: str = ""
    best_performer: str = ""
    status: Literal["healthy", "degraded", "critical"] = "healthy"


class CascadingFailurePrediction(BaseModel):
    """Prediction of a cascading failure starting from a trigger region."""

    __version__: str = "1.0.0"
    prediction_id: str = Field(
        default_factory=lambda: f"CFP-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    trigger_region: str
    predicted_cascade_path: list[str] = Field(default_factory=list)
    cascade_probability: float = Field(ge=0, le=1)
    estimated_time_to_cascade_seconds: int = 0
    mitigation_actions: list[str] = Field(default_factory=list)


class GlobalAnomalyPropagationDetection(BaseModel):
    """Detection of an anomaly propagating across regions."""

    __version__: str = "1.0.0"
    detection_id: str = Field(
        default_factory=lambda: f"GAP-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    anomaly_signature: str
    source_region: str
    propagated_to_regions: list[str] = Field(default_factory=list)
    cross_region_correlation: float = Field(ge=0, le=1)
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    anomaly_type: Literal["latency", "error_rate", "cost", "saturation"] = "latency"


class FederatedReliabilityReport(BaseModel):
    """Comprehensive federated reliability report aggregating all assessments."""

    __version__: str = "1.0.0"
    report_id: str = Field(
        default_factory=lambda: f"FRR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    global_scores: list[GlobalReliabilityScore] = Field(default_factory=list)
    risk_matrices: list[RegionRiskMatrix] = Field(default_factory=list)
    propagation_risks: list[PropagationRisk] = Field(default_factory=list)
    health_indices: list[FederationHealthIndex] = Field(default_factory=list)
    cross_region_scores: list[CrossRegionReliabilityScore] = Field(default_factory=list)
    cluster_healths: list[FactoryClusterHealth] = Field(default_factory=list)
    cascading_predictions: list[CascadingFailurePrediction] = Field(default_factory=list)
    anomaly_detections: list[GlobalAnomalyPropagationDetection] = Field(default_factory=list)
    summary: str = ""
    overall_status: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
