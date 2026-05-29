from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class HallucinationRealityReconciliation(BaseModel):
    __version__: str = "1.0.0"

    reconciliation_id: str = "RVA-HR-"
    hallucination_flags: list[str] = Field(default_factory=list)
    reconciliation_score: float = Field(ge=0, le=1, default=0.0)
    verified_truths: int = Field(ge=0, default=0)
    reconciliation_hash: str = ""


class OutcomeTruthVerification(BaseModel):
    __version__: str = "1.0.0"

    verification_id: str = "RVA-OT-"
    outcomes_verified: int = Field(ge=0, default=0)
    verification_accuracy: float = Field(ge=0, le=1, default=0.0)
    false_positive_rate: float = Field(ge=0, le=1, default=0.0)
    truth_confidence: float = Field(ge=0, le=1, default=0.0)


class ProductionTruthScoring(BaseModel):
    __version__: str = "1.0.0"

    scoring_id: str = "RVA-PT-"
    production_truth_score: float = Field(ge=0, le=1, default=0.0)
    evidence_strength: float = Field(ge=0, le=1, default=0.0)
    truth_decay_rate: float = Field(ge=0, le=1, default=0.0)
    last_verified_hash: str = ""


class RecommendationCorrectnessTracking(BaseModel):
    __version__: str = "1.0.0"

    tracking_id: str = "RVA-RC-"
    recommendations_tracked: int = Field(ge=0, default=0)
    correctness_rate: float = Field(ge=0, le=1, default=0.0)
    false_recommendations: int = Field(ge=0, default=0)
    tracking_lineage: list[str] = Field(default_factory=list)


class DelayedOutcomeValidation(BaseModel):
    __version__: str = "1.0.0"

    validation_id: str = "RVA-DO-"
    delayed_validations: int = Field(ge=0, default=0)
    validation_lag_ms: float = Field(ge=0, default=0.0)
    outcome_match_rate: float = Field(ge=0, le=1, default=0.0)
    delayed_verdicts: list[str] = Field(default_factory=list)


class OperationalAlignmentMetrics(BaseModel):
    __version__: str = "1.0.0"

    alignment_id: str = "RVA-OA-"
    alignment_score: float = Field(ge=0, le=1, default=0.0)
    misalignment_gaps: list[str] = Field(default_factory=list)
    correction_velocity: float = Field(ge=0, le=1, default=0.0)
    alignment_hash: str = ""


class ConfidenceCalibration(BaseModel):
    __version__: str = "1.0.0"

    calibration_id: str = "RVA-CC-"
    calibrated_confidence: float = Field(ge=0, le=1, default=0.0)
    overconfidence_penalty: float = Field(ge=0, le=1, default=0.0)
    calibration_samples: int = Field(ge=0, default=0)
    is_well_calibrated: bool = False


class RealityAlignmentReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    hallucination_reality_reconciliation: Optional[HallucinationRealityReconciliation] = None
    outcome_truth_verification: Optional[OutcomeTruthVerification] = None
    production_truth_scoring: Optional[ProductionTruthScoring] = None
    recommendation_correctness_tracking: Optional[RecommendationCorrectnessTracking] = None
    delayed_outcome_validation: Optional[DelayedOutcomeValidation] = None
    operational_alignment_metrics: Optional[OperationalAlignmentMetrics] = None
    confidence_calibration: Optional[ConfidenceCalibration] = None
    overall_alignment_score: float = Field(ge=0, le=1, default=0.0)
    summary: str = ""
