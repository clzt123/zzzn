"""Human Civilization Symbiosis schemas — Pydantic v2 BaseModel classes."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "CHS"


def _make_id(prefix: str) -> str:
    """Generate a deterministic-looking ID from a short prefix."""
    return f"{PREFIX}-{prefix}-{uuid.uuid4().hex[:8]}"


class LargeScaleHumanAICollaboration(BaseModel):
    __version__: str = "1.0.0"
    collaboration_id: str = Field(default_factory=lambda: _make_id("LC"))
    collaboration_domain: str = ""
    human_population_estimate: int = Field(default=0)
    ai_agents_count: int = Field(default=0)
    collaboration_modality: str = ""
    synergy_score: float = Field(default=0.0)
    human_agency_preservation: float = Field(default=0.0)
    collaboration_outcomes: list[str] = Field(default_factory=list)
    collaboration_hash: str = ""


class GlobalOperationalTrustModel(BaseModel):
    __version__: str = "1.0.0"
    trust_id: str = Field(default_factory=lambda: _make_id("GT"))
    trust_domain: str = ""
    population_segment: str = ""
    trust_index: float = Field(default=0.0)
    trust_velocity: float = Field(default=0.0)
    trust_volatility: float = Field(default=0.0)
    erosion_events_detected: int = Field(default=0)
    trust_restoration_capacity: float = Field(default=0.0)
    trust_hash: str = ""


class CognitiveLoadDecisionHealth(BaseModel):
    __version__: str = "1.0.0"
    health_id: str = Field(default_factory=lambda: _make_id("DH"))
    decision_maker_role: str = ""
    cognitive_load_index: float = Field(default=0.0)
    decision_quality_score: float = Field(default=0.0)
    fatigue_indicators: list[str] = Field(default_factory=list)
    intervention_recommended: bool = False
    decision_latency_ms: int = Field(default=0)
    error_rate: float = Field(default=0.0)
    health_hash: str = ""


class AISocietalImpactGovernance(BaseModel):
    __version__: str = "1.0.0"
    governance_id: str = Field(default_factory=lambda: _make_id("AI"))
    impact_domain: str = ""
    affected_population_segments: list[str] = Field(default_factory=list)
    positive_impact_score: float = Field(default=0.0)
    negative_impact_score: float = Field(default=0.0)
    mitigation_strategies: list[str] = Field(default_factory=list)
    stakeholder_consensus_level: float = Field(default=0.0)
    regulatory_compliance_score: float = Field(default=0.0)
    governance_hash: str = ""


class HumanSovereigntyReinforcement(BaseModel):
    __version__: str = "1.0.0"
    sovereignty_id: str = Field(default_factory=lambda: _make_id("HS"))
    sovereignty_domain: str = ""
    human_override_mechanisms: list[str] = Field(default_factory=list)
    override_success_rate: float = Field(default=0.0)
    ai_decision_reversal_count: int = Field(default=0)
    human_decision_primacy_index: float = Field(default=0.0)
    sovereign_gate_count: int = Field(default=0)
    reinforcement_effectiveness: float = Field(default=0.0)
    sovereignty_hash: str = ""


class CivilizationScaleCoLearning(BaseModel):
    __version__: str = "1.0.0"
    learning_id: str = Field(default_factory=lambda: _make_id("CL"))
    learning_domain: str = ""
    participating_population: int = Field(default=0)
    knowledge_retention_rate: float = Field(default=0.0)
    skill_transfer_effectiveness: float = Field(default=0.0)
    cross_generational_transfer: float = Field(default=0.0)
    collective_intelligence_gain: float = Field(default=0.0)
    learning_artifacts_count: int = Field(default=0)
    learning_hash: str = ""


class CrossCulturalTrustDynamics(BaseModel):
    __version__: str = "1.0.0"
    dynamics_id: str = Field(default_factory=lambda: _make_id("CT"))
    culture_a: str = ""
    culture_b: str = ""
    trust_baseline: float = Field(default=0.0)
    trust_trajectory: str = "STABLE"
    cultural_compatibility_index: float = Field(default=0.0)
    conflict_resolution_effectiveness: float = Field(default=0.0)
    cooperation_frequency: float = Field(default=0.0)
    dynamics_hash: str = ""


class HumanCivilizationSymbiosisReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = ""
    collaboration: Optional[LargeScaleHumanAICollaboration] = None
    global_trust: Optional[GlobalOperationalTrustModel] = None
    decision_health: Optional[CognitiveLoadDecisionHealth] = None
    societal_impact: Optional[AISocietalImpactGovernance] = None
    human_sovereignty: Optional[HumanSovereigntyReinforcement] = None
    civilization_learning: Optional[CivilizationScaleCoLearning] = None
    cross_cultural_trust: Optional[CrossCulturalTrustDynamics] = None
    overall_symbiosis_score: float = Field(default=0.0)
    summary: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)
