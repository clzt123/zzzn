"""operations/reliability/schemas — Pydantic v2 schemas for reliability scoring"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SSEStabilityMetrics(BaseModel):
    """SSE connection stability scoring."""

    drop_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    reconnection_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    avg_reconnect_time_ms: float = 0.0
    stability_score: float = Field(default=100.0, ge=0.0, le=100.0)
    total_connections: int = 0
    total_drops: int = 0


class LLMTimeoutMetrics(BaseModel):
    """LLM timeout rate tracking."""

    timeout_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    total_calls: int = 0
    timeouts: int = 0
    avg_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    latency_health_score: float = Field(default=100.0, ge=0.0, le=100.0)


class HallucinationTrendMetrics(BaseModel):
    """Hallucination rate trending analysis."""

    current_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    slope: float = 0.0
    trend_direction: Literal["improving", "stable", "degrading"] = "stable"
    data_points: int = 0


class RCAAccuracyMetrics(BaseModel):
    """RCA accuracy scoring."""

    accuracy_score: float = Field(default=100.0, ge=0.0, le=100.0)
    total_analyses: int = 0
    correct_root_causes: int = 0
    partial_matches: int = 0
    human_overrides: int = 0


class TenantIsolationHealth(BaseModel):
    """Tenant isolation health scoring."""

    health_score: float = Field(default=100.0, ge=0.0, le=100.0)
    total_tenants: int = 0
    cross_tenant_access_attempts: int = 0
    incidents: list[str] = Field(default_factory=list)


class MESConnectivityHealth(BaseModel):
    """MES connectivity health scoring."""

    health_score: float = Field(default=100.0, ge=0.0, le=100.0)
    total_requests: int = 0
    failures: int = 0
    avg_response_time_ms: float = 0.0
    last_success_timestamp: datetime | None = None


class QueueBackpressureMetrics(BaseModel):
    """Queue backpressure monitoring."""

    backpressure_score: float = Field(default=100.0, ge=0.0, le=100.0)
    queue_depth: int = 0
    queue_capacity: int = 0
    utilization_pct: float = 0.0
    oldest_message_age_seconds: float = 0.0
    consumer_lag: int = 0


class RollbackReadiness(BaseModel):
    """Rollback readiness assessment."""

    readiness_score: float = Field(default=100.0, ge=0.0, le=100.0)
    has_active_baseline: bool = False
    has_backup: bool = False
    last_successful_rollback_days: int = 999
    snapshot_count: int = 0


class FactoryReliabilityScore(BaseModel):
    """Per-factory reliability scoring."""

    factory_id: str
    overall_score: float = Field(default=100.0, ge=0.0, le=100.0)
    components: dict[str, float] = Field(default_factory=dict)


class SLOBreachPrediction(BaseModel):
    """SLO breach prediction via linear regression projection."""

    slo_name: str
    current_value: float = 0.0
    predicted_value_7d: float = 0.0
    breach_probability: float = Field(default=0.0, ge=0.0, le=1.0)
    slope: float = 0.0
    prediction_basis: str = "linear_regression"


class PlatformReliabilityScore(BaseModel):
    """Platform-level aggregate reliability score."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    overall_score: float = Field(default=100.0, ge=0.0, le=100.0)
    sse_stability: float = 100.0
    llm_timeout_health: float = 100.0
    hallucination_trend_health: float = 100.0
    rca_accuracy: float = 100.0
    tenant_isolation_health: float = 100.0
    mes_connectivity_health: float = 100.0
    queue_backpressure_health: float = 100.0
    rollback_readiness: float = 100.0
    factory_scores: list[FactoryReliabilityScore] = Field(default_factory=list)
    slo_predictions: list[SLOBreachPrediction] = Field(default_factory=list)
    summary: str = ""


class ReliabilityReport(BaseModel):
    """Complete reliability report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    platform_score: PlatformReliabilityScore | None = None
    sse_metrics: SSEStabilityMetrics | None = None
    llm_timeout: LLMTimeoutMetrics | None = None
    hallucination_trend: HallucinationTrendMetrics | None = None
    rca_accuracy: RCAAccuracyMetrics | None = None
    tenant_health: TenantIsolationHealth | None = None
    mes_health: MESConnectivityHealth | None = None
    queue_metrics: QueueBackpressureMetrics | None = None
    rollback_readiness: RollbackReadiness | None = None
    summary: str = ""
