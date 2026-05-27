"""federation/knowledge/schemas — Pydantic v2 schemas for federated knowledge layer"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class FederatedInsight(BaseModel):
    """Cross-factory federated insight with lineage tracking."""

    insight_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    source_region: str = ""
    source_factory: str = ""
    insight_type: Literal["pattern", "anomaly", "rca", "defect", "optimization"] = "pattern"
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    payload: dict = Field(default_factory=dict)
    lineage_id: str | None = None
    tenant_ids: list[str] = Field(default_factory=list)


class ConfidenceDistribution(BaseModel):
    """Confidence score distribution across federated insights."""

    distribution_id: str
    __version__: str = "1.0.0"

    insight_type: str
    mean_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    median_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    max_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    sample_count: int = 0
    region_breakdown: dict[str, float] = Field(default_factory=dict)


class LineageGraph(BaseModel):
    """Immutable knowledge lineage graph entry."""

    lineage_id: str
    __version__: str = "1.0.0"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    source_insight_id: str
    derived_insight_ids: list[str] = Field(default_factory=list)
    parent_lineage_id: str | None = None
    transformation: str = ""
    content_hash: str = ""
    immutable: bool = True


class RegionalPatternMap(BaseModel):
    """Pattern presence/absence map across regions."""

    map_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    pattern_name: str
    region_presence: dict[str, bool] = Field(default_factory=dict)
    region_confidence: dict[str, float] = Field(default_factory=dict)
    dominant_region: str | None = None
    cross_region_prevalence: float = Field(default=0.0, ge=0.0, le=1.0)


class CrossFactoryPattern(BaseModel):
    """Pattern detected across multiple factories."""

    pattern_id: str
    __version__: str = "1.0.0"
    detected_at: datetime = Field(default_factory=datetime.utcnow)

    pattern_name: str
    pattern_type: Literal["defect", "performance", "reliability", "cost", "governance"] = "defect"
    affected_factories: list[str] = Field(default_factory=list)
    affected_regions: list[str] = Field(default_factory=list)
    severity: Literal["low", "medium", "high", "critical"] = "low"
    correlation_score: float = Field(default=0.0, ge=0.0, le=1.0)
    supporting_insights: list[str] = Field(default_factory=list)


class FederatedRCACorrelation(BaseModel):
    """Cross-region RCA correlation result."""

    correlation_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    primary_rca_id: str
    correlated_rca_ids: list[str] = Field(default_factory=list)
    correlation_strength: float = Field(default=0.0, ge=0.0, le=1.0)
    shared_root_cause: str = ""
    cross_region: bool = False
    affected_factories: list[str] = Field(default_factory=list)


class SharedDefectIntelligence(BaseModel):
    """Anonymized defect intelligence shared across tenants."""

    defect_id: str
    __version__: str = "1.0.0"
    shared_at: datetime = Field(default_factory=datetime.utcnow)

    defect_signature: str
    defect_category: Literal["code", "config", "data", "infra", "model"] = "code"
    anonymized_description: str = ""
    mitigation_strategy: str = ""
    affected_tenant_count: int = 0
    source_region: str
    shareable: bool = True
    policy_gate_id: str | None = None


class RegionalEmbeddingFederation(BaseModel):
    """Federated embedding aggregation across regions."""

    federation_id: str
    __version__: str = "1.0.0"
    aggregated_at: datetime = Field(default_factory=datetime.utcnow)

    embedding_dimension: int = 0
    region_embeddings: dict[str, list[float]] = Field(default_factory=dict)
    aggregated_embedding: list[float] = Field(default_factory=list)
    aggregation_method: Literal["weighted_average", "federated_averaging", "consensus"] = "federated_averaging"
    divergence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    participant_regions: int = 0


class PolicyFilteredExchange(BaseModel):
    """Policy-gated knowledge exchange record."""

    exchange_id: str
    __version__: str = "1.0.0"
    exchanged_at: datetime = Field(default_factory=datetime.utcnow)

    source_region: str
    target_region: str
    insight_ids: list[str] = Field(default_factory=list)
    policy_rules_applied: list[str] = Field(default_factory=list)
    allowed: bool = True
    denial_reason: str = ""
    audit_trail: list[str] = Field(default_factory=list)


class TenantSafeAggregation(BaseModel):
    """Tenant-isolated safe aggregation result."""

    aggregation_id: str
    __version__: str = "1.0.0"
    aggregated_at: datetime = Field(default_factory=datetime.utcnow)

    metric_name: str
    tenant_count: int = 0
    anonymized_aggregates: dict[str, float] = Field(default_factory=dict)
    minimum_tenant_threshold: int = 3
    safe_to_publish: bool = True
    privacy_risk_score: float = Field(default=0.0, ge=0.0, le=1.0)


class SemanticConflictResolution(BaseModel):
    """Cross-region semantic conflict resolution record."""

    resolution_id: str
    __version__: str = "1.0.0"
    resolved_at: datetime = Field(default_factory=datetime.utcnow)

    conflict_type: Literal["schema", "concept", "label", "threshold", "policy"] = "concept"
    region_a: str
    region_b: str
    conflicting_entity: str
    resolution_strategy: Literal["majority_vote", "confidence_weighted", "manual_override", "region_priority"] = "confidence_weighted"
    resolved_value: str = ""
    resolution_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    overridden_by: str | None = None


class KnowledgeFederationReport(BaseModel):
    """Complete knowledge federation report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    insights: list[FederatedInsight] = Field(default_factory=list)
    patterns: list[CrossFactoryPattern] = Field(default_factory=list)
    rca_correlations: list[FederatedRCACorrelation] = Field(default_factory=list)
    defect_intelligence: list[SharedDefectIntelligence] = Field(default_factory=list)
    embedding_federations: list[RegionalEmbeddingFederation] = Field(default_factory=list)
    exchanges: list[PolicyFilteredExchange] = Field(default_factory=list)
    tenant_aggregations: list[TenantSafeAggregation] = Field(default_factory=list)
    conflict_resolutions: list[SemanticConflictResolution] = Field(default_factory=list)
    confidence_distribution: ConfidenceDistribution | None = None
    lineage_graphs: list[LineageGraph] = Field(default_factory=list)
    summary: str = ""
    overall_health: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
