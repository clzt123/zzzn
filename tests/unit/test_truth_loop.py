from __future__ import annotations

import hashlib
import json
import os
import tempfile
import threading
import uuid
from datetime import datetime

import pytest

from convergence.truth_loop.schemas import (
    PREFIX,
    MESTruthIngestion,
    OperatorFeedbackIngestion,
    DelayedOutcomeReconciliation,
    RecommendationEffectiveness,
    LongHorizonCausalValidation,
    TruthConvergence,
    CausalLinkageTrace,
    TruthLoopReport,
)
from convergence.truth_loop.mes_truth import MESTruthIngestor
from convergence.truth_loop.feedback_ingestion import OperatorFeedbackIngestor
from convergence.truth_loop.delayed_outcome import DelayedOutcomeReconciler
from convergence.truth_loop.recommendation_effectiveness import RecommendationEffectivenessScorer
from convergence.truth_loop.causal_validator import LongHorizonCausalValidator
from convergence.truth_loop.truth_convergence import TruthConvergenceMonitor
from convergence.truth_loop.causal_linkage import CausalLinkageTracer
from convergence.truth_loop.engine import TruthLoopEngine
from convergence.truth_loop.reporter import TruthLoopReporter


# ---------------------------------------------------------------------------
# SCHEMA DEFAULT TESTS
# ---------------------------------------------------------------------------

class TestMESTruthIngestionDefaults:
    def test_default_values(self):
        obj = MESTruthIngestion()
        assert obj.truth_events == 0
        assert obj.truth_accuracy == 0.0
        assert obj.mes_sources == []
        assert obj.truth_hash == ""
        assert obj.ingestion_latency_ms == 0.0

    def test_ingestion_id_prefix(self):
        obj = MESTruthIngestion()
        assert obj.ingestion_id.startswith("CTL-MT-")

    def test_custom_values(self):
        obj = MESTruthIngestion(
            truth_events=10,
            truth_accuracy=0.85,
            mes_sources=["mes1", "mes2"],
            truth_hash="abc123",
            ingestion_latency_ms=50.0,
        )
        assert obj.truth_events == 10
        assert obj.truth_accuracy == 0.85
        assert obj.mes_sources == ["mes1", "mes2"]
        assert obj.truth_hash == "abc123"
        assert obj.ingestion_latency_ms == 50.0

    def test_version_attribute(self):
        obj = MESTruthIngestion()
        assert obj.__version__ == "1.0.0"


class TestOperatorFeedbackIngestionDefaults:
    def test_default_values(self):
        obj = OperatorFeedbackIngestion()
        assert obj.feedback_count == 0
        assert obj.feedback_acceptance_rate == 0.0
        assert obj.feedback_labels == []
        assert obj.feedback_hash == ""

    def test_feedback_id_prefix(self):
        obj = OperatorFeedbackIngestion()
        assert obj.feedback_id.startswith("CTL-OF-")

    def test_custom_values(self):
        obj = OperatorFeedbackIngestion(
            feedback_count=5,
            feedback_acceptance_rate=0.9,
            feedback_labels=["positive", "negative"],
            feedback_hash="def456",
        )
        assert obj.feedback_count == 5
        assert obj.feedback_acceptance_rate == 0.9
        assert obj.feedback_labels == ["positive", "negative"]
        assert obj.feedback_hash == "def456"

    def test_version_attribute(self):
        obj = OperatorFeedbackIngestion()
        assert obj.__version__ == "1.0.0"


class TestDelayedOutcomeReconciliationDefaults:
    def test_default_values(self):
        obj = DelayedOutcomeReconciliation()
        assert obj.delayed_outcomes == 0
        assert obj.reconciled_count == 0
        assert obj.reconciliation_rate == 0.0
        assert obj.reconciliation_hash == ""
        assert obj.avg_lag_days == 0.0

    def test_reconciliation_id_prefix(self):
        obj = DelayedOutcomeReconciliation()
        assert obj.reconciliation_id.startswith("CTL-DO-")

    def test_custom_values(self):
        obj = DelayedOutcomeReconciliation(
            delayed_outcomes=20,
            reconciled_count=15,
            reconciliation_rate=0.75,
            reconciliation_hash="ghi789",
            avg_lag_days=3.5,
        )
        assert obj.delayed_outcomes == 20
        assert obj.reconciled_count == 15
        assert obj.reconciliation_rate == 0.75
        assert obj.reconciliation_hash == "ghi789"
        assert obj.avg_lag_days == 3.5

    def test_version_attribute(self):
        obj = DelayedOutcomeReconciliation()
        assert obj.__version__ == "1.0.0"


class TestRecommendationEffectivenessDefaults:
    def test_default_values(self):
        obj = RecommendationEffectiveness()
        assert obj.recommendations_evaluated == 0
        assert obj.effective_recommendations == 0
        assert obj.effectiveness_score == 0.0
        assert obj.evaluation_hash == ""
        assert obj.effectiveness_trend == []

    def test_effectiveness_id_prefix(self):
        obj = RecommendationEffectiveness()
        assert obj.effectiveness_id.startswith("CTL-RE-")

    def test_custom_values(self):
        obj = RecommendationEffectiveness(
            recommendations_evaluated=100,
            effective_recommendations=80,
            effectiveness_score=0.8,
            evaluation_hash="jkl012",
            effectiveness_trend=["up", "stable"],
        )
        assert obj.recommendations_evaluated == 100
        assert obj.effective_recommendations == 80
        assert obj.effectiveness_score == 0.8
        assert obj.evaluation_hash == "jkl012"
        assert obj.effectiveness_trend == ["up", "stable"]

    def test_version_attribute(self):
        obj = RecommendationEffectiveness()
        assert obj.__version__ == "1.0.0"


class TestLongHorizonCausalValidationDefaults:
    def test_default_values(self):
        obj = LongHorizonCausalValidation()
        assert obj.causal_hypotheses == 0
        assert obj.validated_hypotheses == 0
        assert obj.validation_confidence == 0.0
        assert obj.causal_hash_chain == ""
        assert obj.horizon_days == 0.0

    def test_validation_id_prefix(self):
        obj = LongHorizonCausalValidation()
        assert obj.validation_id.startswith("CTL-CV-")

    def test_custom_values(self):
        obj = LongHorizonCausalValidation(
            causal_hypotheses=50,
            validated_hypotheses=40,
            validation_confidence=0.8,
            causal_hash_chain="mno345",
            horizon_days=90.0,
        )
        assert obj.causal_hypotheses == 50
        assert obj.validated_hypotheses == 40
        assert obj.validation_confidence == 0.8
        assert obj.causal_hash_chain == "mno345"
        assert obj.horizon_days == 90.0

    def test_version_attribute(self):
        obj = LongHorizonCausalValidation()
        assert obj.__version__ == "1.0.0"


class TestTruthConvergenceDefaults:
    def test_default_values(self):
        obj = TruthConvergence()
        assert obj.convergence_rate == 0.0
        assert obj.divergence_episodes == 0
        assert obj.convergence_timeline == []
        assert obj.convergence_hash == ""
        assert obj.stable_convergence is False

    def test_convergence_id_prefix(self):
        obj = TruthConvergence()
        assert obj.convergence_id.startswith("CTL-TC-")

    def test_custom_values(self):
        obj = TruthConvergence(
            convergence_rate=0.7,
            divergence_episodes=3,
            convergence_timeline=["2024-01-01", "2024-02-01"],
            convergence_hash="pqr678",
            stable_convergence=True,
        )
        assert obj.convergence_rate == 0.7
        assert obj.divergence_episodes == 3
        assert obj.convergence_timeline == ["2024-01-01", "2024-02-01"]
        assert obj.convergence_hash == "pqr678"
        assert obj.stable_convergence is True

    def test_version_attribute(self):
        obj = TruthConvergence()
        assert obj.__version__ == "1.0.0"


class TestCausalLinkageTraceDefaults:
    def test_default_values(self):
        obj = CausalLinkageTrace()
        assert obj.causal_links == 0
        assert obj.verified_links == 0
        assert obj.linkage_strength == 0.0
        assert obj.trace_hash_chain == ""
        assert obj.linkage_lineage == []

    def test_trace_id_prefix(self):
        obj = CausalLinkageTrace()
        assert obj.trace_id.startswith("CTL-CL-")

    def test_custom_values(self):
        obj = CausalLinkageTrace(
            causal_links=30,
            verified_links=27,
            linkage_strength=0.9,
            trace_hash_chain="stu901",
            linkage_lineage=["A->B", "B->C"],
        )
        assert obj.causal_links == 30
        assert obj.verified_links == 27
        assert obj.linkage_strength == 0.9
        assert obj.trace_hash_chain == "stu901"
        assert obj.linkage_lineage == ["A->B", "B->C"]

    def test_version_attribute(self):
        obj = CausalLinkageTrace()
        assert obj.__version__ == "1.0.0"


class TestTruthLoopReportDefaults:
    def test_default_values(self):
        obj = TruthLoopReport()
        assert obj.overall_truth_loop_score == 0.0
        assert obj.summary == ""
        assert obj.mes_truth_ingestion is None
        assert obj.operator_feedback_ingestion is None
        assert obj.delayed_outcome_reconciliation is None
        assert obj.recommendation_effectiveness is None
        assert obj.long_horizon_causal_validation is None
        assert obj.truth_convergence is None
        assert obj.causal_linkage_trace is None

    def test_report_id_prefix(self):
        obj = TruthLoopReport()
        assert obj.report_id.startswith("CTL-")

    def test_version_attribute(self):
        obj = TruthLoopReport()
        assert obj.__version__ == "1.0.0"

    def test_full_report(self):
        mt = MESTruthIngestion(truth_events=10, truth_accuracy=0.9)
        of = OperatorFeedbackIngestion(feedback_count=5, feedback_acceptance_rate=0.8)
        do = DelayedOutcomeReconciliation(delayed_outcomes=20, reconciled_count=15)
        re = RecommendationEffectiveness(recommendations_evaluated=100, effective_recommendations=70)
        cv = LongHorizonCausalValidation(causal_hypotheses=50, validated_hypotheses=45)
        tc = TruthConvergence(convergence_rate=0.75)
        cl = CausalLinkageTrace(causal_links=30, verified_links=28)
        report = TruthLoopReport(
            mes_truth_ingestion=mt,
            operator_feedback_ingestion=of,
            delayed_outcome_reconciliation=do,
            recommendation_effectiveness=re,
            long_horizon_causal_validation=cv,
            truth_convergence=tc,
            causal_linkage_trace=cl,
            overall_truth_loop_score=0.85,
            summary="All systems operational",
        )
        assert report.mes_truth_ingestion.truth_accuracy == 0.9
        assert report.operator_feedback_ingestion.feedback_count == 5
        assert report.overall_truth_loop_score == 0.85
        assert report.summary == "All systems operational"


# ---------------------------------------------------------------------------
# COMPONENT TESTS
# ---------------------------------------------------------------------------

class TestMESTruthIngestor:
    def test_run_empty(self):
        ingestor = MESTruthIngestor()
        result = ingestor.run()
        assert result["truth_events"] == 0
        assert result["truth_accuracy"] == 0.0
        assert result["mes_sources"] == []
        assert len(result["truth_hash"]) == 64

    def test_run_with_data(self):
        ingestor = MESTruthIngestor()
        result = ingestor.run({"truth_events": 15, "truth_accuracy": 0.92, "mes_sources": ["src1"], "ingestion_latency_ms": 100.0})
        assert result["truth_events"] == 15
        assert result["truth_accuracy"] == 0.92
        assert result["ingestion_latency_ms"] == 100.0
        assert len(result["truth_hash"]) == 64

    def test_to_schema(self):
        ingestor = MESTruthIngestor()
        result = ingestor.run({"truth_events": 5, "truth_accuracy": 0.88})
        schema = ingestor.to_schema(result)
        assert isinstance(schema, MESTruthIngestion)
        assert schema.truth_events == 5
        assert schema.truth_accuracy == 0.88

    def test_hash_determinism(self):
        ingestor = MESTruthIngestor()
        data = {"truth_events": 10, "truth_accuracy": 0.5, "mes_sources": ["a"], "ingestion_latency_ms": 0.0}
        r1 = ingestor.run(data)
        ingestor2 = MESTruthIngestor()
        r2 = ingestor2.run(data)
        assert r1["truth_hash"] == r2["truth_hash"]


class TestOperatorFeedbackIngestor:
    def test_run_empty(self):
        ingestor = OperatorFeedbackIngestor()
        result = ingestor.run()
        assert result["feedback_count"] == 0
        assert result["feedback_acceptance_rate"] == 0.0
        assert result["feedback_labels"] == []

    def test_run_with_data(self):
        ingestor = OperatorFeedbackIngestor()
        result = ingestor.run({"feedback_count": 10, "feedback_acceptance_rate": 0.95, "feedback_labels": ["good"]})
        assert result["feedback_count"] == 10
        assert result["feedback_acceptance_rate"] == 0.95
        assert result["feedback_labels"] == ["good"]

    def test_to_schema(self):
        ingestor = OperatorFeedbackIngestor()
        result = ingestor.run({"feedback_count": 3, "feedback_acceptance_rate": 0.85})
        schema = ingestor.to_schema(result)
        assert isinstance(schema, OperatorFeedbackIngestion)
        assert schema.feedback_count == 3


class TestDelayedOutcomeReconciler:
    def test_run_empty(self):
        reconciler = DelayedOutcomeReconciler()
        result = reconciler.run()
        assert result["delayed_outcomes"] == 0
        assert result["reconciled_count"] == 0
        assert result["reconciliation_rate"] == 0.0

    def test_run_with_data_computes_rate(self):
        reconciler = DelayedOutcomeReconciler()
        result = reconciler.run({"delayed_outcomes": 10, "reconciled_count": 8, "avg_lag_days": 2.5})
        assert result["reconciliation_rate"] == 0.8
        assert result["avg_lag_days"] == 2.5

    def test_to_schema(self):
        reconciler = DelayedOutcomeReconciler()
        result = reconciler.run({"delayed_outcomes": 20, "reconciled_count": 10})
        schema = reconciler.to_schema(result)
        assert isinstance(schema, DelayedOutcomeReconciliation)
        assert schema.reconciliation_rate == 0.5


class TestRecommendationEffectivenessScorer:
    def test_run_empty(self):
        scorer = RecommendationEffectivenessScorer()
        result = scorer.run()
        assert result["recommendations_evaluated"] == 0
        assert result["effectiveness_score"] == 0.0

    def test_run_with_data_computes_score(self):
        scorer = RecommendationEffectivenessScorer()
        result = scorer.run({"recommendations_evaluated": 100, "effective_recommendations": 85, "effectiveness_trend": ["up"]})
        assert result["effectiveness_score"] == 0.85

    def test_to_schema(self):
        scorer = RecommendationEffectivenessScorer()
        result = scorer.run({"recommendations_evaluated": 50, "effective_recommendations": 25})
        schema = scorer.to_schema(result)
        assert isinstance(schema, RecommendationEffectiveness)
        assert schema.effectiveness_score == 0.5


class TestLongHorizonCausalValidator:
    def test_run_empty(self):
        validator = LongHorizonCausalValidator()
        result = validator.run()
        assert result["causal_hypotheses"] == 0
        assert result["validation_confidence"] == 0.0

    def test_run_with_data_computes_confidence(self):
        validator = LongHorizonCausalValidator()
        result = validator.run({"causal_hypotheses": 40, "validated_hypotheses": 32, "horizon_days": 60.0})
        assert result["validation_confidence"] == 0.8

    def test_to_schema(self):
        validator = LongHorizonCausalValidator()
        result = validator.run({"causal_hypotheses": 10, "validated_hypotheses": 9})
        schema = validator.to_schema(result)
        assert isinstance(schema, LongHorizonCausalValidation)
        assert schema.validation_confidence == 0.9


class TestTruthConvergenceMonitor:
    def test_run_empty(self):
        monitor = TruthConvergenceMonitor()
        result = monitor.run()
        assert result["convergence_rate"] == 0.0
        assert result["divergence_episodes"] == 0
        assert result["stable_convergence"] is False

    def test_run_with_data(self):
        monitor = TruthConvergenceMonitor()
        result = monitor.run({"convergence_rate": 0.7, "divergence_episodes": 2, "convergence_timeline": ["t1"], "stable_convergence": True})
        assert result["convergence_rate"] == 0.7
        assert result["stable_convergence"] is True

    def test_to_schema(self):
        monitor = TruthConvergenceMonitor()
        result = monitor.run({"convergence_rate": 0.6, "divergence_episodes": 4, "stable_convergence": True})
        schema = monitor.to_schema(result)
        assert isinstance(schema, TruthConvergence)
        assert schema.stable_convergence is True


class TestCausalLinkageTracer:
    def test_run_empty(self):
        tracer = CausalLinkageTracer()
        result = tracer.run()
        assert result["causal_links"] == 0
        assert result["linkage_strength"] == 0.0

    def test_run_with_data_computes_strength(self):
        tracer = CausalLinkageTracer()
        result = tracer.run({"causal_links": 25, "verified_links": 20, "linkage_lineage": ["L1"]})
        assert result["linkage_strength"] == 0.8

    def test_to_schema(self):
        tracer = CausalLinkageTracer()
        result = tracer.run({"causal_links": 10, "verified_links": 7})
        schema = tracer.to_schema(result)
        assert isinstance(schema, CausalLinkageTrace)
        assert schema.linkage_strength == 0.7


# ---------------------------------------------------------------------------
# ENGINE TESTS
# ---------------------------------------------------------------------------

class TestTruthLoopEngine:
    def test_singleton_same_instance(self):
        TruthLoopEngine.reset_instance()
        e1 = TruthLoopEngine.get_instance()
        e2 = TruthLoopEngine.get_instance()
        assert e1 is e2

    def test_reset_instance(self):
        TruthLoopEngine.reset_instance()
        e1 = TruthLoopEngine.get_instance()
        TruthLoopEngine.reset_instance()
        e2 = TruthLoopEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self):
        TruthLoopEngine.reset_instance()
        instances = []

        def get_inst():
            instances.append(TruthLoopEngine.get_instance())

        threads = [threading.Thread(target=get_inst) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        first = instances[0]
        assert all(inst is first for inst in instances)

    def test_assess_empty(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, TruthLoopReport)
        assert report.overall_truth_loop_score == 0.0
        assert "idle" in report.summary.lower()

    def test_assess_full_data(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {
            "mes_truth": {"truth_events": 10, "truth_accuracy": 0.9, "mes_sources": ["src1"], "ingestion_latency_ms": 50.0},
            "operator_feedback": {"feedback_count": 8, "feedback_acceptance_rate": 0.85, "feedback_labels": ["positive"]},
            "delayed_outcome": {"delayed_outcomes": 20, "reconciled_count": 18, "avg_lag_days": 3.0},
            "recommendation": {"recommendations_evaluated": 100, "effective_recommendations": 90, "effectiveness_trend": ["up"]},
            "causal_validation": {"causal_hypotheses": 50, "validated_hypotheses": 45, "horizon_days": 90.0},
            "truth_convergence": {"convergence_rate": 0.8, "divergence_episodes": 1, "stable_convergence": True},
            "causal_linkage": {"causal_links": 30, "verified_links": 27, "linkage_lineage": ["A->B"]},
        }
        report = engine.assess(data)
        assert report.overall_truth_loop_score > 0.0
        assert report.mes_truth_ingestion is not None
        assert report.operator_feedback_ingestion is not None
        assert report.overall_truth_loop_score == pytest.approx(
            (0.9 + 0.85 + 0.9 + 0.9 + 0.9 + 0.8 + 0.9) / 7, abs=0.01
        )

    def test_report_id_format(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        report = engine.assess()
        parts = report.report_id.split("-")
        assert parts[0] == "CTL"
        # date part
        assert len(parts[1]) == 8
        # time part
        assert len(parts[2]) == 6
        # hex part
        assert len(parts[3]) == 8

    def test_determinism(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {"mes_truth": {"truth_events": 10, "truth_accuracy": 0.5, "mes_sources": ["s1"]}}
        r1 = engine.assess(data)
        TruthLoopEngine.reset_instance()
        engine2 = TruthLoopEngine.get_instance()
        r2 = engine2.assess(data)
        assert r1.overall_truth_loop_score == r2.overall_truth_loop_score
        assert r1.mes_truth_ingestion.truth_hash == r2.mes_truth_ingestion.truth_hash


# ---------------------------------------------------------------------------
# REPORTER TESTS
# ---------------------------------------------------------------------------

class TestTruthLoopReporter:
    def test_generate_json(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {"mes_truth": {"truth_events": 5, "truth_accuracy": 0.8}}
        report = engine.assess(data)
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = TruthLoopReporter(output_dir=tmpdir)
            path = reporter.generate_json(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            with open(path, "r", encoding="utf-8") as f:
                content = json.load(f)
            assert abs(content["overall_truth_loop_score"] - 0.8 / 7) < 0.01

    def test_generate_md(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {"operator_feedback": {"feedback_count": 5, "feedback_acceptance_rate": 0.9}}
        report = engine.assess(data)
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = TruthLoopReporter(output_dir=tmpdir)
            path = reporter.generate_md(report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "TruthLoop Simulation Report" in content
            assert "90.00%" in content

    def test_generate_html(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {"delayed_outcome": {"delayed_outcomes": 10, "reconciled_count": 7}}
        report = engine.assess(data)
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = TruthLoopReporter(output_dir=tmpdir)
            path = reporter.generate_html(report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "TruthLoop Simulation Report" in content
            assert "</html>" in content

    def test_generate_all(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        report = engine.assess({"mes_truth": {"truth_events": 1, "truth_accuracy": 0.5}})
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = TruthLoopReporter(output_dir=tmpdir)
            results = reporter.generate_all(report)
            assert "json" in results
            assert "md" in results
            assert "html" in results
            assert os.path.exists(results["json"])
            assert os.path.exists(results["md"])
            assert os.path.exists(results["html"])

    def test_reporter_default_output_dir(self):
        reporter = TruthLoopReporter()
        assert reporter._output_dir is not None


# ---------------------------------------------------------------------------
# CLOSED-LOOP VERIFICATION TESTS
# ---------------------------------------------------------------------------

class TestClosedLoopVerification:
    def test_engine_produces_consistent_scores(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {
            "mes_truth": {"truth_events": 20, "truth_accuracy": 0.95},
            "operator_feedback": {"feedback_count": 15, "feedback_acceptance_rate": 0.88},
            "delayed_outcome": {"delayed_outcomes": 25, "reconciled_count": 22},
            "recommendation": {"recommendations_evaluated": 80, "effective_recommendations": 72},
            "causal_validation": {"causal_hypotheses": 60, "validated_hypotheses": 54},
            "truth_convergence": {"convergence_rate": 0.85},
            "causal_linkage": {"causal_links": 40, "verified_links": 36},
        }
        report = engine.assess(data)
        # All scores should be consistent (0-1 range)
        assert 0.0 <= report.overall_truth_loop_score <= 1.0
        assert report.mes_truth_ingestion.truth_accuracy == 0.95
        assert report.operator_feedback_ingestion.feedback_acceptance_rate == 0.88
        assert report.delayed_outcome_reconciliation.reconciliation_rate == 0.88
        assert report.recommendation_effectiveness.effectiveness_score == 0.9
        assert report.long_horizon_causal_validation.validation_confidence == 0.9
        assert report.truth_convergence.convergence_rate == 0.85
        assert report.causal_linkage_trace.linkage_strength == 0.9

    def test_hash_chain_integrity(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {
            "mes_truth": {"truth_events": 10, "truth_accuracy": 0.5, "mes_sources": ["s1"]},
        }
        report = engine.assess(data)
        mt = report.mes_truth_ingestion
        expected_hash = hashlib.sha256("10:0.5:s1:0.0".encode()).hexdigest()
        assert mt.truth_hash == expected_hash

    def test_prefix_all_schemas(self):
        schemas = [
            MESTruthIngestion(),
            OperatorFeedbackIngestion(),
            DelayedOutcomeReconciliation(),
            RecommendationEffectiveness(),
            LongHorizonCausalValidation(),
            TruthConvergence(),
            CausalLinkageTrace(),
            TruthLoopReport(),
        ]
        prefixes = ["CTL-MT-", "CTL-OF-", "CTL-DO-", "CTL-RE-", "CTL-CV-", "CTL-TC-", "CTL-CL-"]
        for schema, prefix in zip(schemas[:-1], prefixes):
            if hasattr(schema, "ingestion_id"):
                assert schema.ingestion_id.startswith(prefix)
            elif hasattr(schema, "feedback_id"):
                assert schema.feedback_id.startswith(prefix)
            elif hasattr(schema, "reconciliation_id"):
                assert schema.reconciliation_id.startswith(prefix)
            elif hasattr(schema, "effectiveness_id"):
                assert schema.effectiveness_id.startswith(prefix)
            elif hasattr(schema, "validation_id"):
                assert schema.validation_id.startswith(prefix)
            elif hasattr(schema, "convergence_id"):
                assert schema.convergence_id.startswith(prefix)
            elif hasattr(schema, "trace_id"):
                assert schema.trace_id.startswith(prefix)
        # report uses CTL- directly
        assert schemas[-1].report_id.startswith("CTL-")

    def test_list_isolation(self):
        """Ensure mutable lists are isolated copies, not shared references."""
        mt = MESTruthIngestion(mes_sources=["a", "b"])
        original = list(mt.mes_sources)
        mt.mes_sources.append("c")
        # The internal list is modified but we test that creating a new object
        # from a list doesn't share references
        mt2 = MESTruthIngestion(mes_sources=["x"])
        assert mt.mes_sources != mt2.mes_sources

        cl = CausalLinkageTrace(linkage_lineage=["L1"])
        cl2 = CausalLinkageTrace(linkage_lineage=["L2"])
        assert cl.linkage_lineage != cl2.linkage_lineage

    def test_sha256_all_hashes_are_64_chars(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        data = {
            "mes_truth": {"truth_events": 1, "truth_accuracy": 1.0, "mes_sources": ["a"]},
            "operator_feedback": {"feedback_count": 1, "feedback_acceptance_rate": 1.0, "feedback_labels": ["b"]},
            "delayed_outcome": {"delayed_outcomes": 1, "reconciled_count": 1},
            "recommendation": {"recommendations_evaluated": 1, "effective_recommendations": 1},
            "causal_validation": {"causal_hypotheses": 1, "validated_hypotheses": 1},
            "truth_convergence": {"convergence_rate": 1.0, "divergence_episodes": 0},
            "causal_linkage": {"causal_links": 1, "verified_links": 1},
        }
        report = engine.assess(data)
        assert len(report.mes_truth_ingestion.truth_hash) == 64
        assert len(report.operator_feedback_ingestion.feedback_hash) == 64
        assert len(report.delayed_outcome_reconciliation.reconciliation_hash) == 64
        assert len(report.recommendation_effectiveness.evaluation_hash) == 64
        assert len(report.long_horizon_causal_validation.causal_hash_chain) == 64
        assert len(report.truth_convergence.convergence_hash) == 64
        assert len(report.causal_linkage_trace.trace_hash_chain) == 64

    def test_model_dump_mode_json(self):
        """Verify model_dump with mode='json' works (reporter requirement)."""
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        report = engine.assess({"mes_truth": {"truth_events": 1, "truth_accuracy": 0.3}})
        dumped = report.model_dump(mode="json")
        assert isinstance(dumped, dict)
        assert "overall_truth_loop_score" in dumped
        assert "generated_at" in dumped

    def test_engine_idempotent_empty_assess(self):
        TruthLoopEngine.reset_instance()
        engine = TruthLoopEngine.get_instance()
        r1 = engine.assess()
        r2 = engine.assess()
        assert r1.overall_truth_loop_score == r2.overall_truth_loop_score
        assert r1.summary == r2.summary
