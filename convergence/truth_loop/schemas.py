from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX: str = "CTL"


class MESTruthIngestion(BaseModel):
    __version__: str = "1.0.0"
    ingestion_id: str = Field(
        default_factory=lambda: f"{PREFIX}-MT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    truth_events: int = Field(default=0, ge=0)
    truth_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    mes_sources: list[str] = Field(default_factory=list)
    truth_hash: str = Field(default="")
    ingestion_latency_ms: float = Field(default=0.0, ge=0.0)


class OperatorFeedbackIngestion(BaseModel):
    __version__: str = "1.0.0"
    feedback_id: str = Field(
        default_factory=lambda: f"{PREFIX}-OF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    feedback_count: int = Field(default=0, ge=0)
    feedback_acceptance_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    feedback_labels: list[str] = Field(default_factory=list)
    feedback_hash: str = Field(default="")


class DelayedOutcomeReconciliation(BaseModel):
    __version__: str = "1.0.0"
    reconciliation_id: str = Field(
        default_factory=lambda: f"{PREFIX}-DO-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    delayed_outcomes: int = Field(default=0, ge=0)
    reconciled_count: int = Field(default=0, ge=0)
    reconciliation_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    reconciliation_hash: str = Field(default="")
    avg_lag_days: float = Field(default=0.0, ge=0.0)


class RecommendationEffectiveness(BaseModel):
    __version__: str = "1.0.0"
    effectiveness_id: str = Field(
        default_factory=lambda: f"{PREFIX}-RE-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    recommendations_evaluated: int = Field(default=0, ge=0)
    effective_recommendations: int = Field(default=0, ge=0)
    effectiveness_score: float = Field(default=0.0, ge=0.0, le=1.0)
    evaluation_hash: str = Field(default="")
    effectiveness_trend: list[str] = Field(default_factory=list)


class LongHorizonCausalValidation(BaseModel):
    __version__: str = "1.0.0"
    validation_id: str = Field(
        default_factory=lambda: f"{PREFIX}-CV-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    causal_hypotheses: int = Field(default=0, ge=0)
    validated_hypotheses: int = Field(default=0, ge=0)
    validation_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    causal_hash_chain: str = Field(default="")
    horizon_days: float = Field(default=0.0, ge=0.0)


class TruthConvergence(BaseModel):
    __version__: str = "1.0.0"
    convergence_id: str = Field(
        default_factory=lambda: f"{PREFIX}-TC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    convergence_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    divergence_episodes: int = Field(default=0, ge=0)
    convergence_timeline: list[str] = Field(default_factory=list)
    convergence_hash: str = Field(default="")
    stable_convergence: bool = Field(default=False)


class CausalLinkageTrace(BaseModel):
    __version__: str = "1.0.0"
    trace_id: str = Field(
        default_factory=lambda: f"{PREFIX}-CL-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    causal_links: int = Field(default=0, ge=0)
    verified_links: int = Field(default=0, ge=0)
    linkage_strength: float = Field(default=0.0, ge=0.0, le=1.0)
    trace_hash_chain: str = Field(default="")
    linkage_lineage: list[str] = Field(default_factory=list)


class TruthLoopReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(
        default_factory=lambda: f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    mes_truth_ingestion: Optional[MESTruthIngestion] = Field(default=None)
    operator_feedback_ingestion: Optional[OperatorFeedbackIngestion] = Field(default=None)
    delayed_outcome_reconciliation: Optional[DelayedOutcomeReconciliation] = Field(default=None)
    recommendation_effectiveness: Optional[RecommendationEffectiveness] = Field(default=None)
    long_horizon_causal_validation: Optional[LongHorizonCausalValidation] = Field(default=None)
    truth_convergence: Optional[TruthConvergence] = Field(default=None)
    causal_linkage_trace: Optional[CausalLinkageTrace] = Field(default=None)
    overall_truth_loop_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
