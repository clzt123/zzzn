from __future__ import annotations

import hashlib
import threading
import uuid
from datetime import datetime
from typing import Any, Optional

from .schemas import (
    ConfidenceCalibration,
    DelayedOutcomeValidation,
    HallucinationRealityReconciliation,
    OperationalAlignmentMetrics,
    OutcomeTruthVerification,
    ProductionTruthScoring,
    RealityAlignmentReport,
    RecommendationCorrectnessTracking,
)
from .hallucination_reconciler import HallucinationReconciler
from .truth_verifier import OutcomeTruthVerifier
from .production_truth_scorer import ProductionTruthScorer
from .recommendation_tracker import RecommendationCorrectnessTracker
from .delayed_validator import DelayedOutcomeValidator
from .alignment_analyzer import OperationalAlignmentAnalyzer
from .confidence_calibrator import ConfidenceCalibrator


class RealityAlignmentEngine:
    """Singleton engine that composes all 7 reality-alignment components."""

    PREFIX = "RVA"
    _instance: Optional[RealityAlignmentEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.hallucination_reconciler = HallucinationReconciler()
        self.truth_verifier = OutcomeTruthVerifier()
        self.production_truth_scorer = ProductionTruthScorer()
        self.recommendation_tracker = RecommendationCorrectnessTracker()
        self.delayed_validator = DelayedOutcomeValidator()
        self.alignment_analyzer = OperationalAlignmentAnalyzer()
        self.confidence_calibrator = ConfidenceCalibrator()

    @classmethod
    def get_instance(cls) -> RealityAlignmentEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: Optional[dict[str, Any]] = None) -> RealityAlignmentReport:
        data = data or {}

        hr_result = self.hallucination_reconciler.run(data.get("hallucination", {}))
        ot_result = self.truth_verifier.run(data.get("outcome_truth", {}))
        pt_result = self.production_truth_scorer.run(data.get("production_truth", {}))
        rc_result = self.recommendation_tracker.run(data.get("recommendation", {}))
        do_result = self.delayed_validator.run(data.get("delayed_outcome", {}))
        oa_result = self.alignment_analyzer.run(data.get("alignment", {}))
        cc_result = self.confidence_calibrator.run(data.get("confidence", {}))

        hr_schema = self.hallucination_reconciler.to_schema(hr_result)
        ot_schema = self.truth_verifier.to_schema(ot_result)
        pt_schema = self.production_truth_scorer.to_schema(pt_result)
        rc_schema = self.recommendation_tracker.to_schema(rc_result)
        do_schema = self.delayed_validator.to_schema(do_result)
        oa_schema = self.alignment_analyzer.to_schema(oa_result)
        cc_schema = self.confidence_calibrator.to_schema(cc_result)

        scores = [
            hr_schema.reconciliation_score,
            ot_schema.verification_accuracy,
            pt_schema.production_truth_score,
            rc_schema.correctness_rate,
            do_schema.outcome_match_rate,
            oa_schema.alignment_score,
            cc_schema.calibrated_confidence,
        ]
        overall = sum(scores) / len(scores) if scores else 0.0
        overall = min(max(overall, 0.0), 1.0)

        report_id = f"{self.PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        summary_parts = [
            f"Reconciliation: {hr_schema.reconciliation_score:.2f}",
            f"Verification: {ot_schema.verification_accuracy:.2f}",
            f"ProductionTruth: {pt_schema.production_truth_score:.2f}",
            f"Correctness: {rc_schema.correctness_rate:.2f}",
            f"OutcomeMatch: {do_schema.outcome_match_rate:.2f}",
            f"Alignment: {oa_schema.alignment_score:.2f}",
            f"Calibration: {cc_schema.calibrated_confidence:.2f}",
        ]
        summary = " | ".join(summary_parts)

        return RealityAlignmentReport(
            report_id=report_id,
            generated_at=datetime.utcnow(),
            hallucination_reality_reconciliation=hr_schema,
            outcome_truth_verification=ot_schema,
            production_truth_scoring=pt_schema,
            recommendation_correctness_tracking=rc_schema,
            delayed_outcome_validation=do_schema,
            operational_alignment_metrics=oa_schema,
            confidence_calibration=cc_schema,
            overall_alignment_score=overall,
            summary=summary,
        )
