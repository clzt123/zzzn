"""federation/regions/schemas — Pydantic v2 schemas for multi-region orchestration"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class RegionConfig(BaseModel):
    """Configuration for a managed region."""

    region_id: str
    region_name: str
    priority: Literal["primary", "secondary", "tertiary"] = "secondary"
    endpoints: dict[str, str] = Field(default_factory=dict)
    is_active: bool = True
    data_residency_zones: list[str] = Field(default_factory=list)


class RegionHealth(BaseModel):
    """Health snapshot for a single region."""

    health_id: str
    __version__: str = "1.0.0"
    region_id: str
    status: Literal["healthy", "degraded", "down", "isolated"] = "healthy"
    latency_ms: float = Field(default=0.0, ge=0.0)
    active_connections: int = 0
    error_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    last_heartbeat: datetime = Field(default_factory=datetime.utcnow)


class RegionFailoverPlan(BaseModel):
    """Failover plan from a source region to a target region."""

    plan_id: str
    __version__: str = "1.0.0"
    source_region: str
    target_region: str
    trigger_conditions: list[str] = Field(default_factory=list)
    steps: list[dict[str, Any]] = Field(default_factory=list)
    deterministic: bool = True
    estimated_downtime_seconds: int = Field(default=0, ge=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CrossRegionReplay(BaseModel):
    """Cross-region event replay for consistency validation."""

    replay_id: str
    __version__: str = "1.0.0"
    source_region: str
    target_region: str
    event_ids: list[str] = Field(default_factory=list)
    replay_status: Literal["pending", "in_progress", "completed", "failed"] = "pending"
    deterministic: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class RegionalRoutingRule(BaseModel):
    """Routing rule between regions."""

    rule_id: str
    __version__: str = "1.0.0"
    source_region: str
    target_region: str
    rule_type: Literal["latency", "residency", "capacity", "failover"] = "latency"
    priority: int = Field(default=0, ge=0)
    active: bool = True
    conditions: dict[str, Any] = Field(default_factory=dict)


class DataResidencyPolicy(BaseModel):
    """Data residency policy for a region."""

    policy_id: str
    __version__: str = "1.0.0"
    region_id: str
    data_types: list[str] = Field(default_factory=list)
    residency_required: bool = True
    allowed_transfer_regions: list[str] = Field(default_factory=list)
    encryption_required: bool = True


class LatencyAwareRoute(BaseModel):
    """Latency-optimized routing entry."""

    route_id: str
    __version__: str = "1.0.0"
    source: str
    target: str
    current_latency_ms: float = Field(default=0.0, ge=0.0)
    threshold_ms: float = Field(default=100.0, ge=0.0)
    optimal_path: bool = False
    alternative_regions: list[str] = Field(default_factory=list)


class RegionIsolationPolicy(BaseModel):
    """Policy for isolating a region."""

    policy_id: str
    __version__: str = "1.0.0"
    region_id: str
    isolation_level: Literal["full", "partial", "network_only", "read_only"] = "full"
    reason: str = ""
    initiated_by: str = "auto"
    auto_isolate: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    restored_at: datetime | None = None


class TraceContinuityProof(BaseModel):
    """Cryptographic proof of cross-region trace continuity."""

    proof_id: str
    __version__: str = "1.0.0"
    trace_id: str
    source_region: str
    target_region: str
    events: list[dict[str, Any]] = Field(default_factory=list)
    continuity_verified: bool = False
    verification_hash: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)


class RegionOrchestrationReport(BaseModel):
    """Complete multi-region orchestration report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    regions: list[RegionConfig] = Field(default_factory=list)
    health_snapshots: list[RegionHealth] = Field(default_factory=list)
    failover_plans: list[RegionFailoverPlan] = Field(default_factory=list)
    replays: list[CrossRegionReplay] = Field(default_factory=list)
    routing_rules: list[RegionalRoutingRule] = Field(default_factory=list)
    residency_policies: list[DataResidencyPolicy] = Field(default_factory=list)
    latency_routes: list[LatencyAwareRoute] = Field(default_factory=list)
    isolation_policies: list[RegionIsolationPolicy] = Field(default_factory=list)
    trace_proofs: list[TraceContinuityProof] = Field(default_factory=list)

    summary: str = ""
    overall_health: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
