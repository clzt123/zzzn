"""ai_network/schemas — Pydantic v2 schemas for AI capability network"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ModelRoute(BaseModel):
    """Route to a specific model/vendor for inference."""

    model_config = {"protected_namespaces": ()}

    route_id: str
    __version__: str = "1.0.0"

    model_name: str = ""
    vendor: str = ""
    capability: Literal["chat", "embedding", "vision", "code", "reasoning"] = "chat"
    priority: int = 0
    active: bool = True
    cost_per_1k_tokens: float = 0.0
    avg_latency_ms: float = 0.0
    region: str = ""


class VendorFederationConfig(BaseModel):
    """Configuration for federating across multiple AI vendors."""

    config_id: str
    __version__: str = "1.0.0"

    vendors: list[str] = Field(default_factory=list)
    primary_vendor: str = ""
    fallback_order: list[str] = Field(default_factory=list)
    failover_threshold_ms: int = 5000
    max_concurrent_vendors: int = 3
    load_balance_strategy: Literal["round_robin", "least_latency", "cost_optimized", "capability_weighted"] = "capability_weighted"


class AdaptiveModelSelection(BaseModel):
    """Adaptive model selection based on workload characteristics."""

    selection_id: str
    __version__: str = "1.0.0"

    workload_type: Literal["chat", "code_gen", "analysis", "summary", "translation"] = "chat"
    selected_model: str = ""
    selected_vendor: str = ""
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    reasoning: str = ""
    alternatives: list[str] = Field(default_factory=list)


class WorkloadAwareInferenceRoute(BaseModel):
    """Route inference based on workload characteristics."""

    route_id: str
    __version__: str = "1.0.0"

    workload_signature: str
    routed_model: str
    routed_vendor: str
    expected_latency_ms: float = 0.0
    expected_cost: float = 0.0
    fallback_model: str = ""
    fallback_vendor: str = ""


class RegionalInferenceFallback(BaseModel):
    """Regional inference failover configuration."""

    fallback_id: str
    __version__: str = "1.0.0"

    primary_region: str
    primary_vendor: str
    fallback_region: str
    fallback_vendor: str
    trigger_conditions: list[str] = Field(default_factory=list)
    auto_failover: bool = True
    failover_tested: bool = False


class CapabilityAwareOrchestration(BaseModel):
    """Orchestration based on model capabilities per vendor."""

    orchestration_id: str
    __version__: str = "1.0.0"

    requirement: str
    required_capability: str
    capable_vendors: list[str] = Field(default_factory=list)
    selected_vendor: str = ""
    selection_reason: str = ""
    capability_scores: dict[str, float] = Field(default_factory=dict)


class RoutingExplanation(BaseModel):
    """Explanation for a routing decision (explainable AI)."""

    explanation_id: str
    __version__: str = "1.0.0"

    route_id: str
    decision_factors: dict[str, float] = Field(default_factory=dict)
    primary_factor: str = ""
    readable_explanation: str = ""
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class DeterministicRouteReplay(BaseModel):
    """Replayable routing decision for audit."""

    replay_id: str
    __version__: str = "1.0.0"

    route_id: str
    original_input_hash: str = ""
    replayed_at: datetime | None = None
    route_consistent: bool = False
    replay_parameters: dict = Field(default_factory=dict)


class VendorIsolationPolicy(BaseModel):
    """Vendor fault isolation policy."""

    isolation_id: str
    __version__: str = "1.0.0"

    vendor: str
    isolation_level: Literal["full", "partial", "throttled", "none"] = "none"
    reason: str = ""
    quarantined_models: list[str] = Field(default_factory=list)
    auto_isolate: bool = True
    recovery_threshold_successes: int = 10


class AICapabilityNetworkReport(BaseModel):
    """Complete AI capability network report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    routes: list[ModelRoute] = Field(default_factory=list)
    vendor_configs: list[VendorFederationConfig] = Field(default_factory=list)
    selections: list[AdaptiveModelSelection] = Field(default_factory=list)
    workload_routes: list[WorkloadAwareInferenceRoute] = Field(default_factory=list)
    regional_fallbacks: list[RegionalInferenceFallback] = Field(default_factory=list)
    orchestrations: list[CapabilityAwareOrchestration] = Field(default_factory=list)
    explanations: list[RoutingExplanation] = Field(default_factory=list)
    replays: list[DeterministicRouteReplay] = Field(default_factory=list)
    isolations: list[VendorIsolationPolicy] = Field(default_factory=list)
    summary: str = ""
    network_health: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
