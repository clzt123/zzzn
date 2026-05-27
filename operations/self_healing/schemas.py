"""operations/self_healing/schemas — Pydantic v2 schemas for self-healing engine"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class RetryOrchestration(BaseModel):
    """Orchestrated retry plan with backoff + jitter."""

    plan_id: str
    target_service: str
    max_retries: int = 3
    base_delay_ms: int = 1000
    max_delay_ms: int = 30000
    jitter: bool = True
    backoff_multiplier: float = 2.0
    current_attempt: int = 0


class CircuitBreakerConfig(BaseModel):
    """Circuit breaker configuration for a service."""

    service_name: str
    failure_threshold: int = 5
    recovery_timeout_ms: int = 30000
    half_open_max_requests: int = 3
    state: Literal["closed", "open", "half_open"] = "closed"
    failure_count: int = 0
    last_failure_time: datetime | None = None


class VendorSwitchAction(BaseModel):
    """Vendor fallback switching action."""

    action_id: str
    from_vendor: str
    to_vendor: str
    reason: str
    trace_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    rollback_vendor: str  # original vendor to revert to


class SSEReconnectPlan(BaseModel):
    """Deterministic SSE reconnect orchestration plan."""

    plan_id: str
    connection_id: str
    max_reconnect_attempts: int = 5
    reconnect_backoff_ms: int = 1000
    steps: list[dict[str, Any]] = Field(default_factory=list)
    deterministic: bool = True


class QueueMitigation(BaseModel):
    """Queue congestion mitigation action plan."""

    mitigation_id: str
    queue_name: str
    current_depth: int = 0
    target_depth: int = 0
    actions: list[str] = Field(default_factory=list)
    expected_recovery_seconds: int = 60


class RunbookRecommendation(BaseModel):
    """Symptom-to-runbook recommendation."""

    recommendation_id: str
    symptom: str
    runbook_name: str
    runbook_path: str | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    match_reason: str = ""


class HealingConfidence(BaseModel):
    """Recovery confidence scoring based on historical success rate."""

    healing_id: str
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    historical_success_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    similar_incidents_count: int = 0
    last_successful_healing: datetime | None = None


class RollbackStrategy(BaseModel):
    """Rollback-safe healing strategy."""

    strategy_id: str
    healing_action: str
    rollback_action: str
    reversible: bool = True
    rollback_verified: bool = False
    pre_healing_snapshot_id: str | None = None


class RecoveryAction(BaseModel):
    """A single recovery action in a healing plan."""

    action_id: str
    action_type: Literal["retry", "circuit_breaker", "vendor_switch", "sse_reconnect", "queue_mitigate", "degraded_mode", "runbook"]
    target: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    order: int = 0
    rollback_strategy: RollbackStrategy | None = None
    trace_id: str = ""
    human_approval_required: bool = False


class HealingTimelineStep(BaseModel):
    """A step in the healing execution timeline."""

    step_id: str
    action: RecoveryAction | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    status: Literal["pending", "in_progress", "completed", "failed", "rolled_back"] = "pending"
    result: str = ""


class HealingPlan(BaseModel):
    """Complete self-healing plan with actions and rollback strategies."""

    plan_id: str
    incident_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    actions: list[RecoveryAction] = Field(default_factory=list)
    timeline: list[HealingTimelineStep] = Field(default_factory=list)
    confidence: HealingConfidence | None = None
    overall_rollback_strategy: str = ""
    human_approval_required: bool = True


class SelfHealingReport(BaseModel):
    """Complete self-healing execution report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    healing_plan: HealingPlan | None = None
    actions_executed: int = 0
    actions_succeeded: int = 0
    actions_failed: int = 0
    actions_rolled_back: int = 0
    overall_result: Literal["healed", "degraded", "failed", "pending"] = "pending"
    summary: str = ""
