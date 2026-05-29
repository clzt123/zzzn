"""security/cognitive/schemas — Pydantic v2 models for cognitive security mesh"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ThreatReasoning(BaseModel):
    """Autonomous threat reasoning intelligence record."""

    __version__: str = "1.0.0"

    threat_id: str = Field(default_factory=lambda: f"CS-TR-{uuid.uuid4().hex[:8]}")
    threat_category: str = "unknown"
    severity_score: float = 0.0
    reasoning_chain: list[str] = Field(default_factory=list)
    detected_indicators: list[str] = Field(default_factory=list)
    recommended_response: str = "monitor"
    confidence_pct: float = 0.0
    detected_at: datetime = Field(default_factory=datetime.utcnow)


class PromptAttackIntelligence(BaseModel):
    """Prompt injection and adversarial prompt attack intelligence."""

    __version__: str = "1.0.0"

    attack_id: str = Field(default_factory=lambda: f"CS-PAI-{uuid.uuid4().hex[:8]}")
    attack_vector: str = "unknown"
    attack_pattern: str = ""
    severity: str = "low"
    affected_models: list[str] = Field(default_factory=list)
    detection_confidence: float = 0.0
    mitigation_applied: bool = False
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)


class MultiLayerAnomaly(BaseModel):
    """Multi-layer anomaly cognition spanning infra, model, data, and access layers."""

    __version__: str = "1.0.0"

    anomaly_id: str = Field(default_factory=lambda: f"CS-MLA-{uuid.uuid4().hex[:8]}")
    affected_layer: str = "infrastructure"
    anomaly_type: str = "unknown"
    anomaly_score: float = 0.0
    correlated_events: list[str] = Field(default_factory=list)
    cross_layer_propagation: bool = False
    detected_at: datetime = Field(default_factory=datetime.utcnow)


class AIAbusePattern(BaseModel):
    """AI abuse pattern detection for unauthorized model usage."""

    __version__: str = "1.0.0"

    pattern_id: str = Field(default_factory=lambda: f"CS-AAP-{uuid.uuid4().hex[:8]}")
    abuse_category: str = "unauthorized_access"
    pattern_signature: str = ""
    occurrence_count: int = 0
    affected_tenants: list[str] = Field(default_factory=list)
    auto_blocked: bool = False
    detected_at: datetime = Field(default_factory=datetime.utcnow)


class CrossRegionSecurityFederation(BaseModel):
    """Security intelligence federation across regions."""

    __version__: str = "1.0.0"

    federation_id: str = Field(default_factory=lambda: f"CS-CRSF-{uuid.uuid4().hex[:8]}")
    federated_regions: list[str] = Field(default_factory=list)
    shared_threat_intel_count: int = 0
    federation_latency_ms: float = 0.0
    sync_status: str = "synced"
    last_synced_at: datetime = Field(default_factory=datetime.utcnow)


class BehavioralDriftScore(BaseModel):
    """Behavioral drift scoring for model and system behavior anomalies."""

    __version__: str = "1.0.0"

    drift_id: str = Field(default_factory=lambda: f"CS-BDS-{uuid.uuid4().hex[:8]}")
    entity_type: str = "model"
    baseline_ref: str = ""
    current_deviation_pct: float = 0.0
    drift_severity: str = "normal"
    requires_intervention: bool = False
    assessed_at: datetime = Field(default_factory=datetime.utcnow)


class CognitiveIntrusionSimulation(BaseModel):
    """Cognitive intrusion simulation for proactive threat assessment."""

    __version__: str = "1.0.0"

    simulation_id: str = Field(default_factory=lambda: f"CS-CIS-{uuid.uuid4().hex[:8]}")
    attack_scenario: str = ""
    simulated_layers: list[str] = Field(default_factory=list)
    success_probability: float = 0.0
    detected_gaps: list[str] = Field(default_factory=list)
    recommended_hardening: list[str] = Field(default_factory=list)
    replay_hash: str = ""
    run_at: datetime = Field(default_factory=datetime.utcnow)


class CognitiveSecurityReport(BaseModel):
    """Composite cognitive security intelligence report."""

    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=lambda: f"CS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    threat_reasonings: list[ThreatReasoning] = Field(default_factory=list)
    prompt_attack_intels: list[PromptAttackIntelligence] = Field(default_factory=list)
    multi_layer_anomalies: list[MultiLayerAnomaly] = Field(default_factory=list)
    ai_abuse_patterns: list[AIAbusePattern] = Field(default_factory=list)
    security_federations: list[CrossRegionSecurityFederation] = Field(default_factory=list)
    behavioral_drifts: list[BehavioralDriftScore] = Field(default_factory=list)
    intrusion_simulations: list[CognitiveIntrusionSimulation] = Field(default_factory=list)
    overall_security_score: float = 100.0
    summary: str = ""
