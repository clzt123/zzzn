"""operations/autoscaling/schemas — typed schemas for adaptive autoscaling"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Cooldown
# ---------------------------------------------------------------------------

class CooldownConfig(BaseModel):
    """Cooldown window configuration to prevent scaling oscillation."""

    config_id: str
    __version__: str = "1.0.0"

    scale_up_cooldown_seconds: int = Field(default=300, ge=0)
    scale_down_cooldown_seconds: int = Field(default=600, ge=0)
    last_scale_up: datetime | None = Field(default=None)
    last_scale_down: datetime | None = Field(default=None)


# ---------------------------------------------------------------------------
# Scaling rule subtypes
# ---------------------------------------------------------------------------

class APIScalingRule(BaseModel):
    """Scaling rule for API service based on queue depth + latency."""

    rule_id: str
    __version__: str = "1.0.0"

    target_service: str
    min_instances: int = Field(default=1, ge=1)
    max_instances: int = Field(default=10, ge=1)
    queue_depth_threshold: int = Field(default=100, ge=1)
    latency_threshold_ms: int = Field(default=500, ge=1)
    scale_increment: int = Field(default=1, ge=1)


class SSEScalingRule(BaseModel):
    """Scaling rule for SSE connections based on connection count + drop rate."""

    rule_id: str
    __version__: str = "1.0.0"

    target_service: str
    min_connections: int = Field(default=10, ge=1)
    max_connections: int = Field(default=1000, ge=1)
    connection_count_threshold: int = Field(default=500, ge=1)
    drop_rate_threshold: float = Field(default=0.05, ge=0.0, le=1.0)
    scale_increment: int = Field(default=50, ge=1)


class WorkerScalingRule(BaseModel):
    """Scaling rule for workers based on token throughput + backlog."""

    rule_id: str
    __version__: str = "1.0.0"

    target_service: str
    min_workers: int = Field(default=1, ge=1)
    max_workers: int = Field(default=20, ge=1)
    backlog_threshold: int = Field(default=50, ge=1)
    throughput_threshold: int = Field(default=100, ge=1)
    scale_increment: int = Field(default=1, ge=1)


class EmbeddingPipelineRule(BaseModel):
    """Scaling rule for embedding pipeline based on queue depth."""

    rule_id: str
    __version__: str = "1.0.0"

    target_pipeline: str
    min_pipelines: int = Field(default=1, ge=1)
    max_pipelines: int = Field(default=5, ge=1)
    queue_depth_threshold: int = Field(default=200, ge=1)
    scale_increment: int = Field(default=1, ge=1)


# ---------------------------------------------------------------------------
# Policy
# ---------------------------------------------------------------------------

class ScalingPolicy(BaseModel):
    """Versioned scaling policy composing rules across all dimensions."""

    policy_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    api_rules: list[APIScalingRule] = Field(default_factory=list)
    sse_rules: list[SSEScalingRule] = Field(default_factory=list)
    worker_rules: list[WorkerScalingRule] = Field(default_factory=list)
    embedding_rules: list[EmbeddingPipelineRule] = Field(default_factory=list)
    cooldown: CooldownConfig | None = Field(default=None)
    approval_required: bool = Field(default=True)


# ---------------------------------------------------------------------------
# Scaling Decision
# ---------------------------------------------------------------------------

class ScalingDecision(BaseModel):
    """A single explainable scaling decision."""

    decision_id: str
    __version__: str = "1.0.0"
    decided_at: datetime = Field(default_factory=datetime.utcnow)

    rule_id: str
    action: Literal["scale_up", "scale_down", "no_op"]
    target: str
    current_count: int = Field(default=0, ge=0)
    desired_count: int = Field(default=0, ge=0)
    reason: str = ""
    explanation: str = ""
    approval_gated: bool = Field(default=True)
    approved: bool = Field(default=False)


# ---------------------------------------------------------------------------
# Vendor Load Balancer
# ---------------------------------------------------------------------------

class VendorLoadBalancer(BaseModel):
    """Vendor load distribution configuration."""

    balancer_id: str
    __version__: str = "1.0.0"

    vendors: list[str] = Field(default_factory=list)
    current_distribution: dict[str, float] = Field(default_factory=dict)
    target_distribution: dict[str, float] = Field(default_factory=dict)
    rebalance_threshold: float = Field(default=0.1, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Tenant-Aware Scaling
# ---------------------------------------------------------------------------

class TenantAwareScaling(BaseModel):
    """Per-tenant scaling profile."""

    profile_id: str
    __version__: str = "1.0.0"

    tenant_id: str
    priority: Literal["critical", "high", "normal", "low"] = "normal"
    min_instances: int = Field(default=1, ge=0)
    max_instances: int = Field(default=5, ge=0)
    burst_capacity: int = Field(default=0, ge=0)


# ---------------------------------------------------------------------------
# Autoscaling Report
# ---------------------------------------------------------------------------

class AutoscalingReport(BaseModel):
    """Complete autoscaling analysis report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    policy: ScalingPolicy | None = None
    decisions: list[ScalingDecision] = Field(default_factory=list)
    vendor_balance: VendorLoadBalancer | None = None
    tenant_profiles: list[TenantAwareScaling] = Field(default_factory=list)
    summary: str = ""
    overall_result: Literal["pending", "applied", "rejected", "partial"] = "pending"
