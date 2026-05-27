from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import threading
import time
import uuid
from datetime import datetime

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from reality.telemetry.anomaly_detector import LiveAnomalyDetector
from reality.telemetry.consistency_scorer import RealityConsistencyScorer
from reality.telemetry.drift_converger import DriftConverger
from reality.telemetry.engine import RealityTelemetryEngine
from reality.telemetry.factory_fingerprinter import FactoryFingerprinter
from reality.telemetry.feedback_correlator import HumanFeedbackCorrelator
from reality.telemetry.reporter import RealityTelemetryReporter
from reality.telemetry.schemas import (
    PREFIX,
    DriftConvergence,
    FactoryBehaviorFingerprint,
    HumanFeedbackCorrelation,
    LiveAnomalyStream,
    RealityConsistencyScore,
    RealityTelemetryReport,
    SignalNormalization,
    TelemetryIngestion,
)
from reality.telemetry.signal_normalizer import SignalNormalizer
from reality.telemetry.telemetry_ingestor import TelemetryIngestor


# ---------------------------------------------------------------------------
# Schema tests
# ---------------------------------------------------------------------------

class TestTelemetryIngestionSchema:
    def test_creation_defaults(self) -> None:
        obj = TelemetryIngestion()
        assert obj.ingestion_id.startswith(f"{PREFIX}-TI-")
        assert obj.source_streams == []
        assert obj.ingestion_rate == 0.0
        assert obj.batch_size == 0
        assert obj.data_freshness_ms == 0.0

    def test_creation_with_values(self) -> None:
        obj = TelemetryIngestion(
            source_streams=["stream-1", "stream-2"],
            ingestion_rate=0.85,
            batch_size=256,
            data_freshness_ms=42.0,
        )
        assert obj.source_streams == ["stream-1", "stream-2"]
        assert obj.ingestion_rate == 0.85
        assert obj.batch_size == 256
        assert obj.data_freshness_ms == 42.0


class TestDriftConvergenceSchema:
    def test_creation_defaults(self) -> None:
        obj = DriftConvergence()
        assert obj.convergence_id.startswith(f"{PREFIX}-DC-")
        assert obj.drift_detected is False
        assert obj.drift_magnitude == 0.0
        assert obj.convergence_rate == 0.0
        assert obj.convergence_steps == 0

    def test_creation_with_values(self) -> None:
        obj = DriftConvergence(
            drift_detected=True,
            drift_magnitude=0.3,
            convergence_rate=0.7,
            convergence_steps=15,
        )
        assert obj.drift_detected is True
        assert obj.drift_magnitude == 0.3
        assert obj.convergence_rate == 0.7
        assert obj.convergence_steps == 15


class TestSignalNormalizationSchema:
    def test_creation_defaults(self) -> None:
        obj = SignalNormalization()
        assert obj.normalization_id.startswith(f"{PREFIX}-SN-")
        assert obj.raw_signal_count == 0
        assert obj.normalized_signals == []
        assert obj.normalization_confidence == 0.0
        assert obj.signal_hash == ""

    def test_creation_with_values(self) -> None:
        obj = SignalNormalization(
            raw_signal_count=5,
            normalized_signals=["a", "b"],
            normalization_confidence=0.95,
            signal_hash="abc123def456",
        )
        assert obj.raw_signal_count == 5
        assert obj.normalized_signals == ["a", "b"]
        assert obj.normalization_confidence == 0.95
        assert obj.signal_hash == "abc123def456"


class TestHumanFeedbackCorrelationSchema:
    def test_creation_defaults(self) -> None:
        obj = HumanFeedbackCorrelation()
        assert obj.correlation_id.startswith(f"{PREFIX}-HF-")
        assert obj.feedback_samples == 0
        assert obj.correlation_score == 0.0
        assert obj.feedback_labels == []
        assert obj.correlation_strength == 0.0

    def test_creation_with_values(self) -> None:
        obj = HumanFeedbackCorrelation(
            feedback_samples=42,
            correlation_score=0.88,
            feedback_labels=["positive", "negative"],
            correlation_strength=0.75,
        )
        assert obj.feedback_samples == 42
        assert obj.correlation_score == 0.88
        assert obj.feedback_labels == ["positive", "negative"]
        assert obj.correlation_strength == 0.75


class TestFactoryBehaviorFingerprintSchema:
    def test_creation_defaults(self) -> None:
        obj = FactoryBehaviorFingerprint()
        assert obj.fingerprint_id.startswith(f"{PREFIX}-FB-")
        assert obj.factory_signatures == []
        assert obj.fingerprint_hash == ""
        assert obj.behavior_stability == 0.0
        assert obj.anomaly_deviation == 0.0

    def test_creation_with_values(self) -> None:
        obj = FactoryBehaviorFingerprint(
            factory_signatures=["sig-a", "sig-b"],
            fingerprint_hash="deadbeef1234",
            behavior_stability=0.91,
            anomaly_deviation=0.12,
        )
        assert obj.factory_signatures == ["sig-a", "sig-b"]
        assert obj.fingerprint_hash == "deadbeef1234"
        assert obj.behavior_stability == 0.91
        assert obj.anomaly_deviation == 0.12


class TestLiveAnomalyStreamSchema:
    def test_creation_defaults(self) -> None:
        obj = LiveAnomalyStream()
        assert obj.stream_id.startswith(f"{PREFIX}-LA-")
        assert obj.anomaly_count == 0
        assert obj.anomaly_types == []
        assert obj.stream_integrity == 0.0
        assert obj.last_anomaly_hash == ""

    def test_creation_with_values(self) -> None:
        obj = LiveAnomalyStream(
            anomaly_count=7,
            anomaly_types=["type-a", "type-b"],
            stream_integrity=0.99,
            last_anomaly_hash="cafebabe5678",
        )
        assert obj.anomaly_count == 7
        assert obj.anomaly_types == ["type-a", "type-b"]
        assert obj.stream_integrity == 0.99
        assert obj.last_anomaly_hash == "cafebabe5678"


class TestRealityConsistencyScoreSchema:
    def test_creation_defaults(self) -> None:
        obj = RealityConsistencyScore()
        assert obj.consistency_id.startswith(f"{PREFIX}-RC-")
        assert obj.overall_consistency == 0.0
        assert obj.signal_consistency == 0.0
        assert obj.feedback_consistency == 0.0
        assert obj.drift_alignment == 0.0

    def test_creation_with_values(self) -> None:
        obj = RealityConsistencyScore(
            overall_consistency=0.85,
            signal_consistency=0.90,
            feedback_consistency=0.80,
            drift_alignment=0.85,
        )
        assert obj.overall_consistency == 0.85
        assert obj.signal_consistency == 0.90
        assert obj.feedback_consistency == 0.80
        assert obj.drift_alignment == 0.85


class TestRealityTelemetryReportSchema:
    def test_creation_defaults(self) -> None:
        obj = RealityTelemetryReport()
        assert obj.report_id.startswith(f"{PREFIX}-")
        assert len(obj.report_id) > 20
        assert isinstance(obj.generated_at, datetime)
        assert obj.telemetry_ingestion is None
        assert obj.drift_convergence is None
        assert obj.signal_normalization is None
        assert obj.human_feedback_correlation is None
        assert obj.factory_behavior_fingerprint is None
        assert obj.live_anomaly_stream is None
        assert obj.reality_consistency_score is None
        assert obj.overall_telemetry_score == 0.0
        assert obj.summary == ""

    def test_creation_with_values(self) -> None:
        ti = TelemetryIngestion(ingestion_rate=0.5)
        rcs = RealityConsistencyScore(overall_consistency=0.9)
        obj = RealityTelemetryReport(
            telemetry_ingestion=ti,
            reality_consistency_score=rcs,
            overall_telemetry_score=0.9,
            summary="All clear",
        )
        assert obj.telemetry_ingestion is not None
        assert obj.telemetry_ingestion.ingestion_rate == 0.5
        assert obj.reality_consistency_score is not None
        assert obj.reality_consistency_score.overall_consistency == 0.9
        assert obj.overall_telemetry_score == 0.9
        assert obj.summary == "All clear"


# ---------------------------------------------------------------------------
# Component tests
# ---------------------------------------------------------------------------

class TestTelemetryIngestor:
    def test_run_with_defaults(self) -> None:
        ingestor = TelemetryIngestor()
        result = ingestor.run()
        assert result["source_streams"] == []
        assert result["ingestion_rate"] == 0.5
        assert result["batch_size"] == 100
        assert result["data_freshness_ms"] == 50.0

    def test_run_with_custom_data(self) -> None:
        ingestor = TelemetryIngestor()
        result = ingestor.run({
            "source_streams": ["s1", "s2"],
            "ingestion_rate": 0.8,
            "batch_size": 512,
            "data_freshness_ms": 30.0,
        })
        assert result["source_streams"] == ["s1", "s2"]
        assert result["ingestion_rate"] == 0.8
        assert result["batch_size"] == 512
        assert result["data_freshness_ms"] == 30.0

    def test_to_schema(self) -> None:
        ingestor = TelemetryIngestor()
        result = ingestor.run({"source_streams": ["s1"], "ingestion_rate": 0.9})
        schema = ingestor.to_schema(result)
        assert isinstance(schema, TelemetryIngestion)
        assert schema.source_streams == ["s1"]
        assert schema.ingestion_rate == 0.9


class TestDriftConverger:
    def test_run_with_defaults(self) -> None:
        converger = DriftConverger()
        result = converger.run()
        assert result["drift_detected"] is False
        assert result["drift_magnitude"] == 0.0
        assert result["convergence_rate"] == 0.0
        assert result["convergence_steps"] == 0

    def test_run_with_custom_data(self) -> None:
        converger = DriftConverger()
        result = converger.run({
            "drift_magnitude": 0.5,
            "convergence_rate": 0.6,
            "convergence_steps": 20,
        })
        assert result["drift_detected"] is True
        assert result["drift_magnitude"] == 0.5
        assert result["convergence_rate"] == 0.6
        assert result["convergence_steps"] == 20

    def test_to_schema(self) -> None:
        converger = DriftConverger()
        result = converger.run({"drift_magnitude": 0.2})
        schema = converger.to_schema(result)
        assert isinstance(schema, DriftConvergence)
        assert schema.drift_detected is True
        assert schema.drift_magnitude == 0.2


class TestSignalNormalizer:
    def test_run_with_defaults(self) -> None:
        normalizer = SignalNormalizer()
        result = normalizer.run()
        assert result["raw_signal_count"] == 0
        assert result["normalized_signals"] == []
        assert result["normalization_confidence"] == 0.0
        assert len(result["signal_hash"]) == 64

    def test_run_with_custom_data(self) -> None:
        normalizer = SignalNormalizer()
        result = normalizer.run({
            "raw_signals": [" Signal-A ", "  sig-b  ", "Signal-C"],
        })
        assert result["raw_signal_count"] == 3
        assert result["normalized_signals"] == ["signal-a", "sig-b", "signal-c"]
        assert result["normalization_confidence"] == 1.0
        assert len(result["signal_hash"]) == 64

    def test_to_schema(self) -> None:
        normalizer = SignalNormalizer()
        result = normalizer.run({"raw_signals": ["X", "Y"]})
        schema = normalizer.to_schema(result)
        assert isinstance(schema, SignalNormalization)
        assert schema.raw_signal_count == 2
        assert schema.normalization_confidence == 1.0


class TestHumanFeedbackCorrelator:
    def test_run_with_defaults(self) -> None:
        correlator = HumanFeedbackCorrelator()
        result = correlator.run()
        assert result["feedback_samples"] == 0
        assert result["correlation_score"] == 0.0
        assert result["feedback_labels"] == []
        assert result["correlation_strength"] == 0.0

    def test_run_with_custom_data(self) -> None:
        correlator = HumanFeedbackCorrelator()
        result = correlator.run({
            "feedback_labels": ["good", "bad", "good"],
            "feedback_samples": 3,
            "correlation_strength": 0.7,
        })
        assert result["feedback_samples"] == 3
        assert result["correlation_score"] == 0.7
        assert result["feedback_labels"] == ["good", "bad", "good"]
        assert result["correlation_strength"] == 0.7

    def test_to_schema(self) -> None:
        correlator = HumanFeedbackCorrelator()
        result = correlator.run({"feedback_samples": 5, "correlation_strength": 0.5})
        schema = correlator.to_schema(result)
        assert isinstance(schema, HumanFeedbackCorrelation)
        assert schema.feedback_samples == 5
        assert schema.correlation_score == 0.5


class TestFactoryFingerprinter:
    def test_run_with_defaults(self) -> None:
        fingerprinter = FactoryFingerprinter()
        result = fingerprinter.run()
        assert result["factory_signatures"] == []
        assert len(result["fingerprint_hash"]) == 64
        assert result["behavior_stability"] == 1.0
        assert result["anomaly_deviation"] == 0.0

    def test_run_with_custom_data(self) -> None:
        fingerprinter = FactoryFingerprinter()
        result = fingerprinter.run({
            "factory_signatures": ["sig-1", "sig-2"],
            "behavior_stability": 0.85,
            "anomaly_deviation": 0.05,
        })
        assert result["factory_signatures"] == ["sig-1", "sig-2"]
        assert len(result["fingerprint_hash"]) == 64
        assert result["behavior_stability"] == 0.85
        assert result["anomaly_deviation"] == 0.05

    def test_to_schema(self) -> None:
        fingerprinter = FactoryFingerprinter()
        result = fingerprinter.run({"factory_signatures": ["a"]})
        schema = fingerprinter.to_schema(result)
        assert isinstance(schema, FactoryBehaviorFingerprint)
        assert schema.factory_signatures == ["a"]
        assert len(schema.fingerprint_hash) == 64


class TestLiveAnomalyDetector:
    def test_run_with_defaults(self) -> None:
        detector = LiveAnomalyDetector()
        result = detector.run()
        assert result["anomaly_count"] == 0
        assert result["anomaly_types"] == []
        assert result["stream_integrity"] == 1.0
        assert result["last_anomaly_hash"] == ""

    def test_run_with_custom_data(self) -> None:
        detector = LiveAnomalyDetector()
        result = detector.run({
            "anomaly_types": ["spike", "drift", "gap"],
            "anomaly_count": 3,
            "stream_integrity": 0.95,
        })
        assert result["anomaly_count"] == 3
        assert result["anomaly_types"] == ["spike", "drift", "gap"]
        assert result["stream_integrity"] == 0.95
        assert len(result["last_anomaly_hash"]) == 64

    def test_to_schema(self) -> None:
        detector = LiveAnomalyDetector()
        result = detector.run({"anomaly_types": ["test"]})
        schema = detector.to_schema(result)
        assert isinstance(schema, LiveAnomalyStream)
        assert schema.anomaly_count == 1
        assert len(schema.last_anomaly_hash) == 64


class TestRealityConsistencyScorer:
    def test_run_with_defaults(self) -> None:
        scorer = RealityConsistencyScorer()
        result = scorer.run()
        assert result["overall_consistency"] == 0.9
        assert result["signal_consistency"] == 0.9
        assert result["feedback_consistency"] == 0.9
        assert result["drift_alignment"] == 0.9

    def test_run_with_custom_data(self) -> None:
        scorer = RealityConsistencyScorer()
        result = scorer.run({
            "signal_consistency": 0.7,
            "feedback_consistency": 0.8,
            "drift_alignment": 0.6,
        })
        assert abs(result["overall_consistency"] - 0.7) < 0.001
        assert result["signal_consistency"] == 0.7
        assert result["feedback_consistency"] == 0.8
        assert result["drift_alignment"] == 0.6

    def test_to_schema(self) -> None:
        scorer = RealityConsistencyScorer()
        result = scorer.run({"signal_consistency": 1.0})
        schema = scorer.to_schema(result)
        assert isinstance(schema, RealityConsistencyScore)
        assert schema.signal_consistency == 1.0


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestRealityTelemetryEngine:
    def test_engine_is_singleton(self) -> None:
        RealityTelemetryEngine.reset_instance()
        e1 = RealityTelemetryEngine.get_instance()
        e2 = RealityTelemetryEngine.get_instance()
        assert e1 is e2

    def test_engine_reset_instance(self) -> None:
        RealityTelemetryEngine.reset_instance()
        e1 = RealityTelemetryEngine.get_instance()
        RealityTelemetryEngine.reset_instance()
        e2 = RealityTelemetryEngine.get_instance()
        assert e1 is not e2

    def test_engine_thread_safety(self) -> None:
        RealityTelemetryEngine.reset_instance()
        instances: list[RealityTelemetryEngine] = []

        def get_instance() -> None:
            e = RealityTelemetryEngine.get_instance()
            instances.append(e)

        threads = []
        for _ in range(10):
            t = threading.Thread(target=get_instance)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances[1:]:
            assert inst is first

    def test_assess_with_empty_data(self) -> None:
        RealityTelemetryEngine.reset_instance()
        engine = RealityTelemetryEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, RealityTelemetryReport)
        assert report.report_id.startswith(f"{PREFIX}-")
        assert isinstance(report.generated_at, datetime)
        assert report.telemetry_ingestion is not None
        assert report.drift_convergence is not None
        assert report.signal_normalization is not None
        assert report.human_feedback_correlation is not None
        assert report.factory_behavior_fingerprint is not None
        assert report.live_anomaly_stream is not None
        assert report.reality_consistency_score is not None

    def test_assess_with_full_data(self) -> None:
        RealityTelemetryEngine.reset_instance()
        engine = RealityTelemetryEngine.get_instance()
        data = {
            "source_streams": ["stream-a", "stream-b"],
            "ingestion_rate": 0.95,
            "batch_size": 1024,
            "data_freshness_ms": 10.0,
            "drift_magnitude": 0.15,
            "convergence_rate": 0.85,
            "convergence_steps": 30,
            "raw_signals": ["X", "Y", "Z"],
            "feedback_labels": ["good", "good", "bad"],
            "correlation_strength": 0.8,
            "factory_signatures": ["f1", "f2"],
            "behavior_stability": 0.9,
            "anomaly_types": ["drift"],
            "stream_integrity": 0.98,
            "signal_consistency": 0.7,
            "feedback_consistency": 0.8,
            "drift_alignment": 0.6,
        }
        report = engine.assess(data)
        assert report.telemetry_ingestion is not None
        assert report.telemetry_ingestion.ingestion_rate == 0.95
        assert report.telemetry_ingestion.source_streams == ["stream-a", "stream-b"]
        assert report.drift_convergence is not None
        assert report.drift_convergence.drift_detected is True
        assert report.reality_consistency_score is not None
        assert abs(report.reality_consistency_score.overall_consistency - 0.7) < 0.001
        assert report.overall_telemetry_score > 0.0

    def test_report_id_format(self) -> None:
        RealityTelemetryEngine.reset_instance()
        engine = RealityTelemetryEngine.get_instance()
        report = engine.assess()
        rid = report.report_id
        assert rid.startswith(f"{PREFIX}-")
        parts = rid.split("-")
        assert len(parts) >= 4
        date_part = f"{parts[1]}-{parts[2]}"
        assert len(parts[1]) == 8
        assert len(parts[2]) == 6

    def test_report_id_uniqueness(self) -> None:
        RealityTelemetryEngine.reset_instance()
        engine = RealityTelemetryEngine.get_instance()
        ids = set()
        for _ in range(10):
            report = engine.assess()
            ids.add(report.report_id)
        assert len(ids) == 10

    def test_assess_determinism(self) -> None:
        RealityTelemetryEngine.reset_instance()
        engine = RealityTelemetryEngine.get_instance()
        data = {
            "raw_signals": ["A", "B", "C"],
            "factory_signatures": ["f1"],
            "signal_consistency": 0.5,
            "feedback_consistency": 0.5,
            "drift_alignment": 0.5,
        }
        report1 = engine.assess(data)
        report2 = engine.assess(data)
        assert report1.telemetry_ingestion is not None
        assert report2.telemetry_ingestion is not None
        assert report1.telemetry_ingestion.ingestion_rate == report2.telemetry_ingestion.ingestion_rate
        if report1.signal_normalization and report2.signal_normalization:
            assert report1.signal_normalization.signal_hash == report2.signal_normalization.signal_hash

    def test_assess_determinism_with_seed(self) -> None:
        RealityTelemetryEngine.reset_instance()
        engine = RealityTelemetryEngine.get_instance()
        data = {
            "raw_signals": ["S1", "S2"],
            "signal_consistency": 0.5,
            "feedback_consistency": 0.5,
            "drift_alignment": 0.5,
        }
        r1 = engine.assess(data)
        r2 = engine.assess(data)
        assert r1.overall_telemetry_score == pytest.approx(r2.overall_telemetry_score, abs=0.001)

    def test_engine_reset_restores_initial_state(self) -> None:
        RealityTelemetryEngine.reset_instance()
        e1 = RealityTelemetryEngine.get_instance()
        report1 = e1.assess()
        RealityTelemetryEngine.reset_instance()
        e2 = RealityTelemetryEngine.get_instance()
        report2 = e2.assess()
        assert report1.report_id != report2.report_id


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestRealityTelemetryReporter:
    @pytest.fixture
    def sample_report(self) -> RealityTelemetryReport:
        ingestor = TelemetryIngestor()
        ingestor_result = ingestor.run({"source_streams": ["s1"], "ingestion_rate": 0.9})
        ti = ingestor.to_schema(ingestor_result)

        rcs = RealityConsistencyScore(
            overall_consistency=0.85,
            signal_consistency=0.9,
            feedback_consistency=0.8,
            drift_alignment=0.85,
        )

        return RealityTelemetryReport(
            telemetry_ingestion=ti,
            reality_consistency_score=rcs,
            overall_telemetry_score=0.85,
            summary="Test report",
        )

    def test_export_json(self, sample_report: RealityTelemetryReport) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RealityTelemetryReporter(output_dir=tmpdir)
            filepath = reporter.export_json(sample_report)
            assert os.path.exists(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == sample_report.report_id
            assert data["overall_telemetry_score"] == 0.85
            assert data["telemetry_ingestion"] is not None

    def test_export_markdown(self, sample_report: RealityTelemetryReport) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RealityTelemetryReporter(output_dir=tmpdir)
            filepath = reporter.export_markdown(sample_report)
            assert os.path.exists(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "RealityTelemetry Simulation Report" in content
            assert sample_report.report_id in content
            assert "Ingestion Rate" in content
            assert "Reality Consistency Score" in content

    def test_export_html(self, sample_report: RealityTelemetryReport) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RealityTelemetryReporter(output_dir=tmpdir)
            filepath = reporter.export_html(sample_report)
            assert os.path.exists(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "RealityTelemetry Simulation Report" in content
            assert sample_report.report_id in content
            assert "<table>" in content
            assert "Ingestion Rate" in content


# ---------------------------------------------------------------------------
# Validation tests
# ---------------------------------------------------------------------------

class TestValidation:
    def test_prefix_is_rtm(self) -> None:
        assert PREFIX == "RTM"

    def test_list_fields_are_distinct_per_instance(self) -> None:
        obj1 = TelemetryIngestion(source_streams=["a"], ingestion_rate=0.5)
        obj2 = TelemetryIngestion(source_streams=["b"], ingestion_rate=0.7)
        assert obj1.source_streams == ["a"]
        assert obj2.source_streams == ["b"]
        assert obj1.source_streams is not obj2.source_streams

    def test_consistency_with_known_data(self) -> None:
        scorer = RealityConsistencyScorer()
        result = scorer.run({
            "signal_consistency": 0.6,
            "feedback_consistency": 0.7,
            "drift_alignment": 0.8,
        })
        expected = (0.6 + 0.7 + 0.8) / 3.0
        assert result["overall_consistency"] == pytest.approx(expected)

    def test_drift_convergence_calculation(self) -> None:
        converger = DriftConverger()
        result_below = converger.run({"drift_magnitude": 0.05})
        assert result_below["drift_detected"] is False

        result_above = converger.run({"drift_magnitude": 0.5})
        assert result_above["drift_detected"] is True

    def test_correlation_with_samples(self) -> None:
        correlator = HumanFeedbackCorrelator()
        result = correlator.run({"feedback_samples": 50})
        assert result["correlation_score"] == 0.5
        assert result["correlation_strength"] == 0.5

    def test_signal_hash_deterministic(self) -> None:
        normalizer = SignalNormalizer()
        r1 = normalizer.run({"raw_signals": ["A", "B"]})
        r2 = normalizer.run({"raw_signals": ["A", "B"]})
        assert r1["signal_hash"] == r2["signal_hash"]

    def test_fingerprint_hash_deterministic(self) -> None:
        fingerprinter = FactoryFingerprinter()
        r1 = fingerprinter.run({"factory_signatures": ["sig1", "sig2"]})
        r2 = fingerprinter.run({"factory_signatures": ["sig1", "sig2"]})
        assert r1["fingerprint_hash"] == r2["fingerprint_hash"]

    def test_anomaly_hash_uses_sha256(self) -> None:
        detector = LiveAnomalyDetector()
        result = detector.run({"anomaly_types": ["test"]})
        assert result["last_anomaly_hash"] == hashlib.sha256("test".encode("utf-8")).hexdigest()

    def test_mutable_defaults_are_factory_based(self) -> None:
        """Verify that modifying list fields on one instance does not affect another."""
        a = TelemetryIngestion(source_streams=["x"])
        b = TelemetryIngestion()
        a.source_streams.append("y")
        assert b.source_streams == []
        assert "y" not in b.source_streams
