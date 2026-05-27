"""infrastructure/brain/schemas.py — Pydantic v2 schemas for infrastructure brain"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class InfrastructureCognition(BaseModel):
    """Cognitive assessment of the current infrastructure state."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    cpu_utilization_percent: float = 0.0
    memory_utilization_percent: float = 0.0
    disk_utilization_percent: float = 0.0
    network_throughput_mbps: float = 0.0
    active_nodes: int = 0
    degraded_nodes: int = 0
    failed_nodes: int = 0
    overall_health_score: float = 0.0
    anomalies_detected: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class PredictiveCapacityForecast(BaseModel):
    """Forecast of future capacity requirements."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    forecast_horizon_hours: int = 24
    predicted_cpu_demand: float = 0.0
    predicted_memory_demand_gb: float = 0.0
    predicted_storage_demand_gb: float = 0.0
    predicted_network_demand_mbps: float = 0.0
    confidence_interval_lower: float = 0.0
    confidence_interval_upper: float = 0.0
    scaling_recommendations: list[str] = Field(default_factory=list)
    peak_usage_window_start: str = ""
    peak_usage_window_end: str = ""
    predicted_cost_per_hour: float = 0.0


class GlobalWorkloadCognition(BaseModel):
    """Cognitive analysis of global workloads across regions."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    total_workloads: int = 0
    active_regions: int = 0
    region_distribution: dict[str, int] = Field(default_factory=dict)
    workload_types: dict[str, int] = Field(default_factory=dict)
    average_latency_ms: float = 0.0
    throughput_requests_per_sec: float = 0.0
    bottleneck_regions: list[str] = Field(default_factory=list)
    idle_capacity_percent: float = 0.0
    migration_candidates: list[dict[str, Any]] = Field(default_factory=list)
    global_health_score: float = 0.0


class AIAwareBalancing(BaseModel):
    """AI-aware infrastructure load balancing results."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    current_load_distribution: dict[str, float] = Field(default_factory=dict)
    optimal_load_distribution: dict[str, float] = Field(default_factory=dict)
    rebalance_actions: list[str] = Field(default_factory=list)
    traffic_shift_percent: float = 0.0
    ai_model_inference_priority: str = "medium"
    gpu_allocation_percent: float = 0.0
    preemptible_workloads: list[str] = Field(default_factory=list)
    balancing_strategy: str = "round-robin"
    estimated_impact_score: float = 0.0


class AutonomousTopologyAdaptation(BaseModel):
    """Self-adapting topology configuration."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    current_topology: dict[str, Any] = Field(default_factory=dict)
    proposed_topology: dict[str, Any] = Field(default_factory=dict)
    adaptation_triggers: list[str] = Field(default_factory=list)
    nodes_to_add: int = 0
    nodes_to_remove: int = 0
    connections_to_reroute: int = 0
    estimated_downtime_seconds: float = 0.0
    rollback_plan: list[str] = Field(default_factory=list)
    adaptation_confidence: float = 0.0
    topology_health_before: float = 0.0
    topology_health_after: float = 0.0


class RegionalResilienceOrchestration(BaseModel):
    """Regional resilience planning and orchestration results."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    region_states: dict[str, str] = Field(default_factory=dict)
    failover_readiness_percent: float = 0.0
    disaster_recovery_rpo_seconds: float = 0.0
    disaster_recovery_rto_seconds: float = 0.0
    backup_verification_status: dict[str, str] = Field(default_factory=dict)
    resilience_score: float = 0.0
    vulnerable_regions: list[str] = Field(default_factory=list)
    redundancy_level: str = "none"
    active_active_capable: bool = False
    recommended_improvements: list[str] = Field(default_factory=list)
    last_dr_test_date: str = ""


class InfrastructureRiskForecast(BaseModel):
    """Infrastructure risk prediction and assessment."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    overall_risk_level: str = "low"
    risk_categories: dict[str, str] = Field(default_factory=dict)
    high_risk_assets: list[str] = Field(default_factory=list)
    predicted_failures: list[dict[str, Any]] = Field(default_factory=list)
    mean_time_between_failures_hours: float = 0.0
    mean_time_to_recover_minutes: float = 0.0
    vulnerability_count: int = 0
    patch_compliance_percent: float = 100.0
    security_incident_probability: float = 0.0
    cost_at_risk: float = 0.0
    mitigation_actions: list[str] = Field(default_factory=list)
    forecast_window_days: int = 30


class InfrastructureBrainReport(BaseModel):
    """Composite report aggregating all infrastructure brain assessments."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    report_id: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    cognition: InfrastructureCognition | None = None
    capacity_forecast: PredictiveCapacityForecast | None = None
    workload_cognition: GlobalWorkloadCognition | None = None
    ai_balancing: AIAwareBalancing | None = None
    topology_adaptation: AutonomousTopologyAdaptation | None = None
    resilience_orchestration: RegionalResilienceOrchestration | None = None
    risk_forecast: InfrastructureRiskForecast | None = None
    overall_score: float = 0.0
    summary: str = ""
    recommendations: list[str] = Field(default_factory=list)
    critical_alerts: list[str] = Field(default_factory=list)
