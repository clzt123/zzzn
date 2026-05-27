from __future__ import annotations

import hashlib
import json
import os
import tempfile
import threading
import uuid
from datetime import datetime

import pytest

from validation.reality_alignment.schemas import (
    ConfidenceCalibration,
    DelayedOutcomeValidation,
    HallucinationRealityReconciliation,
    OperationalAlignmentMetrics,
    OutcomeTruthVerification,
    ProductionTruthScoring,
    RealityAlignmentReport,
    RecommendationCorrectnessTracking,
)
from validation.reality_alignment.hallucination_reconciler import HallucinationReconciler
from validation.reality_alignment.truth_verifier import OutcomeTruthVerifier
from validation.reality_alignment.production_truth_scorer import ProductionTruthScorer
from validation.reality_alignment.recommendation_tracker import RecommendationCorrectnessTracker
from validation.reality_alignment.delayed_validator import DelayedOutcomeValidator
from validation.reality_alignment.alignment_analyzer import OperationalAlignmentAnalyzer
from validation.reality_alignment.confidence_calibrator import ConfidenceCalibrator
from validation.reality_alignment.engine import RealityAlignmentEngine
from validation.reality_alignment.reporter import RealityAlignmentReporter


# ---------------------------------------------------------------------------
# Schema default tests
# ---------------------------------------------------------------------------

class TestHallucinationRealityReconciliationSchema:
    def test_defaults(self) -> None:
        obj = HallucinationRealityReconciliation()
        assert obj.reconciliation_id == "RVA-HR-"
        assert obj.hallucination_flags == []
        assert obj.reconciliation_score == 0.0
        assert obj.verified_truths == 0
        assert obj.reconciliation_hash == ""

    def test_custom_values(self) -> None:
        obj = HallucinationRealityReconciliation(
            reconciliation_id="RVA-HR-20260101",
            hallucination_flags=["fake_fact", "contradiction"],
            reconciliation_score=0.92,
            verified_truths=7,
            reconciliation_hash="abc123",
        )
        assert obj.reconciliation_id == "RVA-HR-20260101"
        assert obj.hallucination_flags == ["fake_fact", "contradiction"]
        assert obj.reconciliation_score == 0.92
        assert obj.verified_truths == 7
        assert obj.reconciliation_hash == "abc123"


class TestOutcomeTruthVerificationSchema:
    def test_defaults(self) -> None:
        obj = OutcomeTruthVerification()
        assert obj.verification_id == "RVA-OT-"
        assert obj.outcomes_verified == 0
        assert obj.verification_accuracy == 0.0
        assert obj.false_positive_rate == 0.0
        assert obj.truth_confidence == 0.0

    def test_custom_values(self) -> None:
        obj = OutcomeTruthVerification(
            verification_id="RVA-OT-CUSTOM",
            outcomes_verified=30,
            verification_accuracy=0.88,
            false_positive_rate=0.05,
            truth_confidence=0.82,
        )
        assert obj.verification_id == "RVA-OT-CUSTOM"
        assert obj.outcomes_verified == 30
        assert obj.verification_accuracy == 0.88
        assert obj.false_positive_rate == 0.05
        assert obj.truth_confidence == 0.82


class TestProductionTruthScoringSchema:
    def test_defaults(self) -> None:
        obj = ProductionTruthScoring()
        assert obj.scoring_id == "RVA-PT-"
        assert obj.production_truth_score == 0.0
        assert obj.evidence_strength == 0.0
        assert obj.truth_decay_rate == 0.0
        assert obj.last_verified_hash == ""

    def test_custom_values(self) -> None:
        obj = ProductionTruthScoring(
            scoring_id="RVA-PT-CUSTOM",
            production_truth_score=0.78,
            evidence_strength=0.72,
            truth_decay_rate=0.15,
            last_verified_hash="def456",
        )
        assert obj.scoring_id == "RVA-PT-CUSTOM"
        assert obj.production_truth_score == 0.78
        assert obj.evidence_strength == 0.72
        assert obj.truth_decay_rate == 0.15
        assert obj.last_verified_hash == "def456"


class TestRecommendationCorrectnessTrackingSchema:
    def test_defaults(self) -> None:
        obj = RecommendationCorrectnessTracking()
        assert obj.tracking_id == "RVA-RC-"
        assert obj.recommendations_tracked == 0
        assert obj.correctness_rate == 0.0
        assert obj.false_recommendations == 0
        assert obj.tracking_lineage == []

    def test_custom_values(self) -> None:
        obj = RecommendationCorrectnessTracking(
            tracking_id="RVA-RC-CUSTOM",
            recommendations_tracked=50,
            correctness_rate=0.84,
            false_recommendations=3,
            tracking_lineage=["step1", "step2"],
        )
        assert obj.tracking_id == "RVA-RC-CUSTOM"
        assert obj.recommendations_tracked == 50
        assert obj.correctness_rate == 0.84
        assert obj.false_recommendations == 3
        assert obj.tracking_lineage == ["step1", "step2"]


class TestDelayedOutcomeValidationSchema:
    def test_defaults(self) -> None:
        obj = DelayedOutcomeValidation()
        assert obj.validation_id == "RVA-DO-"
        assert obj.delayed_validations == 0
        assert obj.validation_lag_ms == 0.0
        assert obj.outcome_match_rate == 0.0
        assert obj.delayed_verdicts == []

    def test_custom_values(self) -> None:
        obj = DelayedOutcomeValidation(
            validation_id="RVA-DO-CUSTOM",
            delayed_validations=15,
            validation_lag_ms=250.0,
            outcome_match_rate=0.80,
            delayed_verdicts=["matched", "mismatched"],
        )
        assert obj.validation_id == "RVA-DO-CUSTOM"
        assert obj.delayed_validations == 15
        assert obj.validation_lag_ms == 250.0
        assert obj.outcome_match_rate == 0.80
        assert obj.delayed_verdicts == ["matched", "mismatched"]


class TestOperationalAlignmentMetricsSchema:
    def test_defaults(self) -> None:
        obj = OperationalAlignmentMetrics()
        assert obj.alignment_id == "RVA-OA-"
        assert obj.alignment_score == 0.0
        assert obj.misalignment_gaps == []
        assert obj.correction_velocity == 0.0
        assert obj.alignment_hash == ""

    def test_custom_values(self) -> None:
        obj = OperationalAlignmentMetrics(
            alignment_id="RVA-OA-CUSTOM",
            alignment_score=0.76,
            misalignment_gaps=["gap1", "gap2"],
            correction_velocity=0.68,
            alignment_hash="ghi789",
        )
        assert obj.alignment_id == "RVA-OA-CUSTOM"
        assert obj.alignment_score == 0.76
        assert obj.misalignment_gaps == ["gap1", "gap2"]
        assert obj.correction_velocity == 0.68
        assert obj.alignment_hash == "ghi789"


class TestConfidenceCalibrationSchema:
    def test_defaults(self) -> None:
        obj = ConfidenceCalibration()
        assert obj.calibration_id == "RVA-CC-"
        assert obj.calibrated_confidence == 0.0
        assert obj.overconfidence_penalty == 0.0
        assert obj.calibration_samples == 0
        assert obj.is_well_calibrated is False

    def test_custom_values(self) -> None:
        obj = ConfidenceCalibration(
            calibration_id="RVA-CC-CUSTOM",
            calibrated_confidence=0.75,
            overconfidence_penalty=0.10,
            calibration_samples=100,
            is_well_calibrated=True,
        )
        assert obj.calibration_id == "RVA-CC-CUSTOM"
        assert obj.calibrated_confidence == 0.75
        assert obj.overconfidence_penalty == 0.10
        assert obj.calibration_samples == 100
        assert obj.is_well_calibrated is True


class TestRealityAlignmentReportSchema:
    def test_defaults(self) -> None:
        obj = RealityAlignmentReport()
        assert obj.report_id == ""
        assert isinstance(obj.generated_at, datetime)
        assert obj.hallucination_reality_reconciliation is None
        assert obj.outcome_truth_verification is None
        assert obj.production_truth_scoring is None
        assert obj.recommendation_correctness_tracking is None
        assert obj.delayed_outcome_validation is None
        assert obj.operational_alignment_metrics is None
        assert obj.confidence_calibration is None
        assert obj.overall_alignment_score == 0.0
        assert obj.summary == ""


# ---------------------------------------------------------------------------
# Component tests
# ---------------------------------------------------------------------------

class TestHallucinationReconcilerComponent:
    def test_run_defaults(self) -> None:
        c = HallucinationReconciler()
        result = c.run()
        assert result["reconciliation_id"].startswith("RVA-HR-")
        assert isinstance(result["hallucination_flags"], list)
        assert 0.0 <= result["reconciliation_score"] <= 1.0
        assert result["verified_truths"] >= 0
        assert len(result["reconciliation_hash"]) == 64

    def test_run_custom(self) -> None:
        c = HallucinationReconciler()
        result = c.run({"hallucination_flags": ["fake"], "reconciliation_score": 0.5, "verified_truths": 5})
        assert result["hallucination_flags"] == ["fake"]
        assert result["reconciliation_score"] == 0.5
        assert result["verified_truths"] == 5

    def test_to_schema(self) -> None:
        c = HallucinationReconciler()
        result = c.run()
        schema = c.to_schema(result)
        assert isinstance(schema, HallucinationRealityReconciliation)
        assert schema.reconciliation_id == result["reconciliation_id"]


class TestOutcomeTruthVerifierComponent:
    def test_run_defaults(self) -> None:
        c = OutcomeTruthVerifier()
        result = c.run()
        assert result["verification_id"].startswith("RVA-OT-")
        assert 0.0 <= result["verification_accuracy"] <= 1.0

    def test_to_schema(self) -> None:
        c = OutcomeTruthVerifier()
        result = c.run()
        schema = c.to_schema(result)
        assert isinstance(schema, OutcomeTruthVerification)


class TestProductionTruthScorerComponent:
    def test_run_defaults(self) -> None:
        c = ProductionTruthScorer()
        result = c.run()
        assert result["scoring_id"].startswith("RVA-PT-")
        assert len(result["last_verified_hash"]) == 64

    def test_to_schema(self) -> None:
        c = ProductionTruthScorer()
        result = c.run()
        schema = c.to_schema(result)
        assert isinstance(schema, ProductionTruthScoring)


class TestRecommendationCorrectnessTrackerComponent:
    def test_run_defaults(self) -> None:
        c = RecommendationCorrectnessTracker()
        result = c.run()
        assert result["tracking_id"].startswith("RVA-RC-")
        assert result["tracking_lineage"] == []

    def test_run_custom(self) -> None:
        c = RecommendationCorrectnessTracker()
        result = c.run({"tracking_lineage": ["a", "b"], "false_recommendations": 5})
        assert result["tracking_lineage"] == ["a", "b"]
        assert result["false_recommendations"] == 5

    def test_to_schema(self) -> None:
        c = RecommendationCorrectnessTracker()
        result = c.run()
        schema = c.to_schema(result)
        assert isinstance(schema, RecommendationCorrectnessTracking)


class TestDelayedOutcomeValidatorComponent:
    def test_run_defaults(self) -> None:
        c = DelayedOutcomeValidator()
        result = c.run()
        assert result["validation_id"].startswith("RVA-DO-")
        assert result["delayed_verdicts"] == []

    def test_to_schema(self) -> None:
        c = DelayedOutcomeValidator()
        result = c.run()
        schema = c.to_schema(result)
        assert isinstance(schema, DelayedOutcomeValidation)


class TestOperationalAlignmentAnalyzerComponent:
    def test_run_defaults(self) -> None:
        c = OperationalAlignmentAnalyzer()
        result = c.run()
        assert result["alignment_id"].startswith("RVA-OA-")
        assert len(result["alignment_hash"]) == 64

    def test_to_schema(self) -> None:
        c = OperationalAlignmentAnalyzer()
        result = c.run()
        schema = c.to_schema(result)
        assert isinstance(schema, OperationalAlignmentMetrics)


class TestConfidenceCalibratorComponent:
    def test_run_defaults(self) -> None:
        c = ConfidenceCalibrator()
        result = c.run()
        assert result["calibration_id"].startswith("RVA-CC-")

    def test_to_schema(self) -> None:
        c = ConfidenceCalibrator()
        result = c.run()
        schema = c.to_schema(result)
        assert isinstance(schema, ConfidenceCalibration)


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestRealityAlignmentEngine:
    def setup_method(self) -> None:
        RealityAlignmentEngine.reset_instance()

    def test_singleton(self) -> None:
        e1 = RealityAlignmentEngine.get_instance()
        e2 = RealityAlignmentEngine.get_instance()
        assert e1 is e2

    def test_reset_instance(self) -> None:
        e1 = RealityAlignmentEngine.get_instance()
        RealityAlignmentEngine.reset_instance()
        e2 = RealityAlignmentEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self) -> None:
        instances: list[RealityAlignmentEngine] = []

        def get_instance_in_thread() -> None:
            instances.append(RealityAlignmentEngine.get_instance())

        threads = [threading.Thread(target=get_instance_in_thread) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert all(inst is instances[0] for inst in instances)

    def test_assess_empty_data(self) -> None:
        engine = RealityAlignmentEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, RealityAlignmentReport)
        assert report.report_id.startswith("RVA-")
        assert report.hallucination_reality_reconciliation is not None
        assert report.outcome_truth_verification is not None
        assert report.production_truth_scoring is not None
        assert report.recommendation_correctness_tracking is not None
        assert report.delayed_outcome_validation is not None
        assert report.operational_alignment_metrics is not None
        assert report.confidence_calibration is not None
        assert 0.0 <= report.overall_alignment_score <= 1.0

    def test_assess_full_data(self) -> None:
        engine = RealityAlignmentEngine.get_instance()
        report = engine.assess({
            "hallucination": {"hallucination_flags": ["flaw"], "reconciliation_score": 0.9},
            "outcome_truth": {"verification_accuracy": 0.95},
            "production_truth": {"production_truth_score": 0.8},
            "recommendation": {"correctness_rate": 0.9},
            "delayed_outcome": {"outcome_match_rate": 0.85},
            "alignment": {"alignment_score": 0.88},
            "confidence": {"calibrated_confidence": 0.92},
        })
        assert report.hallucination_reality_reconciliation.reconciliation_score == 0.9
        assert report.outcome_truth_verification.verification_accuracy == 0.95
        assert report.overall_alignment_score > 0.0

    def test_report_id_format(self) -> None:
        engine = RealityAlignmentEngine.get_instance()
        report = engine.assess()
        assert report.report_id.startswith("RVA-")
        parts = report.report_id.split("-")
        assert len(parts) >= 4  # RVA-date-time-8hex
        assert len(parts[-1]) == 8

    def test_deterministic_with_same_data(self) -> None:
        import time
        engine = RealityAlignmentEngine.get_instance()
        data = {"hallucination": {"reconciliation_score": 0.88}}
        report1 = engine.assess(data)
        time.sleep(0.1)
        report2 = engine.assess(data)
        # Same input should produce same scores
        assert report1.overall_alignment_score == report2.overall_alignment_score
        assert report1.hallucination_reality_reconciliation.reconciliation_score == \
               report2.hallucination_reality_reconciliation.reconciliation_score


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestRealityAlignmentReporter:
    def test_export_json(self) -> None:
        engine = RealityAlignmentEngine.get_instance()
        report = engine.assess()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RealityAlignmentReporter(tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == report.report_id

    def test_export_markdown(self) -> None:
        engine = RealityAlignmentEngine.get_instance()
        report = engine.assess()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RealityAlignmentReporter(tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "RealityAlignment Simulation Report" in content
            assert report.report_id in content

    def test_export_html(self) -> None:
        engine = RealityAlignmentEngine.get_instance()
        report = engine.assess()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RealityAlignmentReporter(tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "RealityAlignment Simulation Report" in content
            assert "<table>" in content


# ---------------------------------------------------------------------------
# Reality-alignment domain tests
# ---------------------------------------------------------------------------

class TestHallucinationReconciliationScoring:
    def test_hallucination_reconciliation_scoring(self) -> None:
        reconciler = HallucinationReconciler()
        result = reconciler.run({
            "hallucination_flags": ["contradiction", "unverified"],
            "reconciliation_score": 0.45,
            "verified_truths": 3,
        })
        assert result["reconciliation_score"] == 0.45
        assert len(result["hallucination_flags"]) == 2
        assert result["verified_truths"] == 3
        assert isinstance(result["reconciliation_hash"], str)

    def test_outcome_truth_verification_accuracy(self) -> None:
        verifier = OutcomeTruthVerifier()
        result = verifier.run({
            "outcomes_verified": 50,
            "verification_accuracy": 0.91,
            "false_positive_rate": 0.03,
            "truth_confidence": 0.87,
        })
        assert result["verification_accuracy"] == 0.91
        assert result["false_positive_rate"] == 0.03
        assert result["truth_confidence"] == 0.87

    def test_production_truth_scoring(self) -> None:
        scorer = ProductionTruthScorer()
        result = scorer.run({
            "production_truth_score": 0.66,
            "evidence_strength": 0.55,
            "truth_decay_rate": 0.25,
        })
        assert result["production_truth_score"] == 0.66
        assert result["evidence_strength"] == 0.55
        assert result["truth_decay_rate"] == 0.25


# ---------------------------------------------------------------------------
# Confidence calibration tests
# ---------------------------------------------------------------------------

class TestConfidenceCalibrationDomain:
    def test_calibration_penalizes_overconfidence(self) -> None:
        calibrator = ConfidenceCalibrator()
        result = calibrator.run({
            "calibrated_confidence": 0.90,
            "overconfidence_penalty": 0.40,
            "calibration_samples": 200,
        })
        assert result["calibrated_confidence"] == 0.90
        assert result["overconfidence_penalty"] == 0.40
        # High penalty should affect calibration status
        assert result["is_well_calibrated"] is False

    def test_well_calibrated_threshold(self) -> None:
        calibrator = ConfidenceCalibrator()
        # confidence > 0.70 and penalty < 0.30 => well calibrated
        result = calibrator.run({
            "calibrated_confidence": 0.85,
            "overconfidence_penalty": 0.10,
            "calibration_samples": 500,
        })
        assert result["is_well_calibrated"] is True

        # confidence <= 0.70 => not well calibrated
        result2 = calibrator.run({
            "calibrated_confidence": 0.60,
            "overconfidence_penalty": 0.10,
        })
        assert result2["is_well_calibrated"] is False


# ---------------------------------------------------------------------------
# Delayed outcome tests
# ---------------------------------------------------------------------------

class TestDelayedOutcomeDomain:
    def test_delayed_validation_lag(self) -> None:
        validator = DelayedOutcomeValidator()
        result = validator.run({
            "delayed_validations": 20,
            "validation_lag_ms": 500.0,
        })
        assert result["validation_lag_ms"] == 500.0
        assert result["delayed_validations"] == 20

    def test_outcome_match_rate(self) -> None:
        validator = DelayedOutcomeValidator()
        result = validator.run({
            "outcome_match_rate": 0.72,
            "delayed_verdicts": ["match", "match", "mismatch"],
        })
        assert result["outcome_match_rate"] == 0.72
        assert len(result["delayed_verdicts"]) == 3


# ---------------------------------------------------------------------------
# Determinism and isolation tests
# ---------------------------------------------------------------------------

class TestDeterminism:
    def test_deterministic_alignment_scoring(self) -> None:
        """With identical data, deterministic components produce identical results."""
        reconciler = HallucinationReconciler()
        data = {"reconciliation_score": 0.75, "verified_truths": 10}
        r1 = reconciler.run(data)
        r2 = reconciler.run(data)
        assert r1["reconciliation_score"] == r2["reconciliation_score"]
        assert r1["verified_truths"] == r2["verified_truths"]
        assert r1["reconciliation_hash"] == r2["reconciliation_hash"]

    def test_prefix_consistency(self) -> None:
        """All IDs should start with RVA- prefix."""
        reconciler = HallucinationReconciler()
        r = reconciler.run()
        assert r["reconciliation_id"].startswith("RVA-HR-")

        verifier = OutcomeTruthVerifier()
        r = verifier.run()
        assert r["verification_id"].startswith("RVA-OT-")

        scorer = ProductionTruthScorer()
        r = scorer.run()
        assert r["scoring_id"].startswith("RVA-PT-")

        tracker = RecommendationCorrectnessTracker()
        r = tracker.run()
        assert r["tracking_id"].startswith("RVA-RC-")

        validator = DelayedOutcomeValidator()
        r = validator.run()
        assert r["validation_id"].startswith("RVA-DO-")

        analyzer = OperationalAlignmentAnalyzer()
        r = analyzer.run()
        assert r["alignment_id"].startswith("RVA-OA-")

        calibrator = ConfidenceCalibrator()
        r = calibrator.run()
        assert r["calibration_id"].startswith("RVA-CC-")

    def test_list_isolation(self) -> None:
        """Modifying a returned list should not affect internal state."""
        reconciler = HallucinationReconciler()
        result1 = reconciler.run({"hallucination_flags": ["a"]})
        flags = result1["hallucination_flags"]
        flags.append("b")
        result2 = reconciler.run({"hallucination_flags": ["a"]})
        assert result2["hallucination_flags"] == ["a"]

    def test_hash_uses_sha256(self) -> None:
        """All hashes should be 64-character SHA-256 hex strings."""
        reconciler = HallucinationReconciler()
        result = reconciler.run()
        assert len(result["reconciliation_hash"]) == 64
        # Verify it's valid hex
        int(result["reconciliation_hash"], 16)
