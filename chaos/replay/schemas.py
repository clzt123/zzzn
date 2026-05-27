"""chaos/replay/schemas — Pydantic v2 schemas for chaos replay"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ExecutionTrace(BaseModel):
    """A single execution trace record from a historical incident."""

    trace_id: str
    incident_id: str
    timestamp: datetime
    step: int = 0
    action: str  # e.g., "sse_connect", "llm_call", "tool_invoke"
    service: str = ""
    input_data: dict[str, Any] = Field(default_factory=dict)
    output_data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    duration_ms: float = 0.0


class SSEReplayStep(BaseModel):
    """An SSE event step for deterministic replay."""

    step: int
    event_type: str
    data: dict[str, Any] = Field(default_factory=dict)
    expected_response: dict[str, Any] | None = None
    delay_ms: int = 0


class OrchestratorFaultSpec(BaseModel):
    """Fault injection specification for orchestrator recovery testing."""

    fault_id: str
    fault_type: Literal["process_crash", "memory_pressure", "thread_exhaustion", "deadlock"]
    target_service: str
    injection_point: str  # e.g., "before_llm_call", "after_tool_invoke"
    expected_recovery_behavior: str
    recovery_timeout_ms: int = 30000


class MESOutageSpec(BaseModel):
    """MES outage specification for graceful degradation testing."""

    outage_id: str
    outage_type: Literal["full_outage", "partial_degradation", "slow_response", "connection_refused"]
    duration_seconds: int = 60
    expected_fallback: str  # e.g., "cached_response", "degraded_analysis"
    max_acceptable_error_rate: float = 0.05


class QueueCongestionSpec(BaseModel):
    """Queue congestion specification for backpressure testing."""

    congestion_id: str
    queue_name: str
    congestion_type: Literal["depth_spike", "consumer_stall", "message_flood"]
    target_depth: int = 1000
    duration_seconds: int = 120
    expected_backpressure_behavior: str
    max_acceptable_lag: int = 100


class VendorTimeoutSpec(BaseModel):
    """Vendor timeout specification for circuit breaker testing."""

    timeout_id: str
    vendor_name: str
    timeout_type: Literal["connection_timeout", "read_timeout", "total_timeout"]
    timeout_ms: int = 30000
    expected_circuit_breaker: bool = True
    expected_fallback: str = "error_response"


class ReplayManifest(BaseModel):
    """A YAML-parsed chaos replay manifest."""

    manifest_id: str
    __version__: str = "1.0.0"
    incident_name: str
    description: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    traces: list[ExecutionTrace] = Field(default_factory=list)
    sse_steps: list[SSEReplayStep] = Field(default_factory=list)
    orchestrator_faults: list[OrchestratorFaultSpec] = Field(default_factory=list)
    mes_outages: list[MESOutageSpec] = Field(default_factory=list)
    queue_congestions: list[QueueCongestionSpec] = Field(default_factory=list)
    vendor_timeouts: list[VendorTimeoutSpec] = Field(default_factory=list)


class ReplayResult(BaseModel):
    """Result of a single chaos replay scenario."""

    scenario_id: str
    scenario_type: str
    passed: bool
    expected_behavior: str
    actual_behavior: str
    duration_ms: float = 0.0
    errors: list[str] = Field(default_factory=list)
    metrics: dict[str, float] = Field(default_factory=dict)


class ReplayReport(BaseModel):
    """Complete chaos replay report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    manifest: ReplayManifest | None = None
    results: list[ReplayResult] = Field(default_factory=list)
    total_scenarios: int = 0
    passed_scenarios: int = 0
    failed_scenarios: int = 0
    overall_verdict: Literal["pass", "fail", "partial"] = "pass"
    summary: str = ""
