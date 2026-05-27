from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "SHA"

__version__: str = "1.0.0"


def _make_id(prefix_segment: str) -> str:
    """Generate a deterministic report-style ID."""
    return f"{PREFIX}-{prefix_segment}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


def _content_hash(*values: str) -> str:
    """SHA-256 hash of concatenated content values."""
    return hashlib.sha256("|".join(values).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Schema: OperatorCoLearningSession
# ---------------------------------------------------------------------------
class OperatorCoLearningSession(BaseModel):
    """Tracks an operator's skill acquisition via co-learning with the AI."""

    session_id: str = Field(default_factory=lambda: _make_id("CL"))
    operator_id: str = "anon"
    skill_focus: str = ""
    learning_gain: float = Field(default=0.0, ge=0.0, le=1.0)
    interaction_count: int = Field(default=0, ge=0)
    session_hash: str = ""


# ---------------------------------------------------------------------------
# Schema: AITrustDynamicModel
# ---------------------------------------------------------------------------
class AITrustDynamicModel(BaseModel):
    """Models the dynamic evolution of operator trust in the AI system."""

    model_id: str = Field(default_factory=lambda: _make_id("TD"))
    operator_id: str = "anon"
    trust_score: float = Field(default=0.0, ge=0.0, le=1.0)
    trust_trajectory: list[float] = Field(default_factory=list)
    trust_volatility: float = Field(default=0.0, ge=0.0, le=1.0)
    calibration_events: int = Field(default=0, ge=0)
    trust_hash: str = ""


# ---------------------------------------------------------------------------
# Schema: CognitiveLoadMeasurement
# ---------------------------------------------------------------------------
class CognitiveLoadMeasurement(BaseModel):
    """Measures the cognitive burden placed on the operator during tasks."""

    measurement_id: str = Field(default_factory=lambda: _make_id("CL"))
    operator_id: str = "anon"
    task_complexity: float = Field(default=0.0, ge=0.0, le=1.0)
    cognitive_load_index: float = Field(default=0.0, ge=0.0, le=1.0)
    attention_demand: float = Field(default=0.0, ge=0.0, le=1.0)
    load_hash: str = ""


# ---------------------------------------------------------------------------
# Schema: ExplainabilityAugmentation
# ---------------------------------------------------------------------------
class ExplainabilityAugmentation(BaseModel):
    """Augments AI outputs with explanations to improve operator comprehension."""

    augmentation_id: str = Field(default_factory=lambda: _make_id("EA"))
    explanation_type: str = ""
    clarity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    operator_comprehension: float = Field(default=0.0, ge=0.0, le=1.0)
    augmentation_effectiveness: float = Field(default=0.0, ge=0.0, le=1.0)
    augmentation_hash: str = ""


# ---------------------------------------------------------------------------
# Schema: HumanAIDecisionCoevolution
# ---------------------------------------------------------------------------
class HumanAIDecisionCoevolution(BaseModel):
    """Tracks how human and AI decision-making co-evolves over time."""

    coevolution_id: str = Field(default_factory=lambda: _make_id("HD"))
    decision_domain: str = ""
    human_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    ai_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    joint_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    synergy_gain: float = Field(default=0.0, ge=0.0, le=1.0)
    coevolution_hash: str = ""


# ---------------------------------------------------------------------------
# Schema: SymbioticPerformanceMetric
# ---------------------------------------------------------------------------
class SymbioticPerformanceMetric(BaseModel):
    """Compares human-only, AI-only, and symbiotic (collaborative) performance."""

    metric_id: str = Field(default_factory=lambda: _make_id("SP"))
    metric_name: str = ""
    human_only_performance: float = Field(default=0.0, ge=0.0, le=1.0)
    ai_only_performance: float = Field(default=0.0, ge=0.0, le=1.0)
    symbiotic_performance: float = Field(default=0.0, ge=0.0, le=1.0)
    performance_boost: float = Field(default=0.0, ge=0.0, le=1.0)
    metric_hash: str = ""


# ---------------------------------------------------------------------------
# Schema: TrustCalibrationEvent
# ---------------------------------------------------------------------------
class TrustCalibrationEvent(BaseModel):
    """Records a single trust calibration event (before/after snapshots)."""

    calibration_id: str = Field(default_factory=lambda: _make_id("TC"))
    operator_id: str = "anon"
    trust_before: float = Field(default=0.0, ge=0.0, le=1.0)
    trust_after: float = Field(default=0.0, ge=0.0, le=1.0)
    calibration_trigger: str = ""
    calibration_hash: str = ""


# ---------------------------------------------------------------------------
# Schema: SymbioticOpsReport  (aggregate report)
# ---------------------------------------------------------------------------
class SymbioticOpsReport(BaseModel):
    """Aggregated symbiotic operations report combining all seven dimensions."""

    report_id: str = Field(default_factory=lambda: _make_id(""))
    generated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    co_learning: Optional[OperatorCoLearningSession] = None
    trust_dynamics: Optional[AITrustDynamicModel] = None
    cognitive_load: Optional[CognitiveLoadMeasurement] = None
    explainability: Optional[ExplainabilityAugmentation] = None
    decision_coevolution: Optional[HumanAIDecisionCoevolution] = None
    performance: Optional[SymbioticPerformanceMetric] = None
    trust_calibration: Optional[TrustCalibrationEvent] = None
    overall_symbiotic_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = ""
