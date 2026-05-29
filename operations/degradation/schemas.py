"""operations/degradation/schemas — typed schemas for autonomous degradation"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Degradation State
# ---------------------------------------------------------------------------

class DegradationState(BaseModel):
    """Current degradation state of the system."""

    state_id: str
    __version__: str = "1.0.0"

    current_state: Literal["normal", "degraded_sse", "partial_orchestrator", "fallback_only", "low_cost", "emergency_safe"] = "normal"
    previous_state: str = "normal"
    transitioned_at: datetime = Field(default_factory=datetime.utcnow)
    revertible: bool = True


# ---------------------------------------------------------------------------
# Degradation Policy
# ---------------------------------------------------------------------------

class DegradationPolicy(BaseModel):
    """Semver-versioned degradation policy."""

    policy_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    max_degradation_level: int = Field(default=3, ge=1, le=5)
    auto_degrade: bool = True
    require_approval: bool = True
    cooldown_minutes: int = Field(default=5, ge=1)
    allowed_states: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Degradation Action
# ---------------------------------------------------------------------------

class DegradationAction(BaseModel):
    """A single degradation or restoration action."""

    action_id: str
    __version__: str = "1.0.0"

    action_type: Literal[
        "sse_degrade",
        "orchestrator_partial_disable",
        "fallback_only",
        "low_cost_mode",
        "tenant_priority_routing",
        "emergency_safe_mode",
        "restore",
    ]
    target: str
    parameters: dict = Field(default_factory=dict)
    human_approval_required: bool = True
    revertible: bool = True
    reversion_action: str = ""


# ---------------------------------------------------------------------------
# Mode-specific schemas
# ---------------------------------------------------------------------------

class SSEGracefulDegradation(BaseModel):
    """SSE graceful degradation config."""

    config_id: str
    __version__: str = "1.0.0"

    max_reconnect_attempts: int = Field(default=3, ge=1)
    reduce_connections_to: int = Field(default=100, ge=1)
    disable_new_connections: bool = False


class OrchestratorPartial(BaseModel):
    """Partial orchestrator disablement config."""

    config_id: str
    __version__: str = "1.0.0"

    disable_components: list[str] = Field(default_factory=list)
    keep_critical_path: bool = True
    max_queue_depth: int = Field(default=100, ge=1)


class FallbackOnlyMode(BaseModel):
    """Fallback-only inference routing config."""

    config_id: str
    __version__: str = "1.0.0"

    primary_vendor_disabled: bool = True
    fallback_vendor: str = "openai"
    max_fallback_concurrency: int = Field(default=50, ge=1)


class LowCostInferenceMode(BaseModel):
    """Budget-constrained inference config."""

    config_id: str
    __version__: str = "1.0.0"

    max_cost_per_1k_tokens: float = Field(default=0.01, ge=0.0)
    preferred_vendors: list[str] = Field(default_factory=list)
    disable_expensive_models: bool = True


class TenantPriorityRouting(BaseModel):
    """Priority-based tenant routing config."""

    config_id: str
    __version__: str = "1.0.0"

    priority_order: list[str] = Field(default_factory=list)
    throttle_low_priority: bool = True
    reserve_capacity_pct: float = Field(default=20.0, ge=0.0, le=100.0)


class EmergencySafeMode(BaseModel):
    """System-wide emergency safe mode config."""

    config_id: str
    __version__: str = "1.0.0"

    disable_all_inference: bool = True
    allow_only_reads: bool = True
    notify_stakeholders: bool = True
    auto_recovery_minutes: int = Field(default=60, ge=1)


# ---------------------------------------------------------------------------
# Degradation Report
# ---------------------------------------------------------------------------

class DegradationReport(BaseModel):
    """Complete degradation analysis report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    policy: DegradationPolicy | None = None
    current_state: DegradationState | None = None
    actions: list[DegradationAction] = Field(default_factory=list)
    sse_config: SSEGracefulDegradation | None = None
    orchestrator_config: OrchestratorPartial | None = None
    fallback_config: FallbackOnlyMode | None = None
    low_cost_config: LowCostInferenceMode | None = None
    tenant_priority_config: TenantPriorityRouting | None = None
    emergency_config: EmergencySafeMode | None = None
    summary: str = ""
    overall_result: Literal["pending", "degraded", "restored", "emergency"] = "pending"
