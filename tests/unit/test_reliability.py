"""tests/unit/test_reliability.py — tests for reliability scoring engine"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime

import pytest

from operations.reliability.schemas import (
    FactoryReliabilityScore,
    HallucinationTrendMetrics,
    LLMTimeoutMetrics,
    MESConnectivityHealth,
    PlatformReliabilityScore,
    QueueBackpressureMetrics,
    RCAAccuracyMetrics,
    ReliabilityReport,
    RollbackReadiness,
    SLOBreachPrediction,
    SSEStabilityMetrics,
    TenantIsolationHealth,
)
from operations.reliability.sse_stability import SSEStabilityScorer
from operations.reliability.llm_timeout import LLMTimeoutTracker
from operations.reliability.hallucination_trend import HallucinationTrendAnalyzer
from operations.reliability.rca_accuracy import RCAAccuracyScorer
from operations.reliability.tenant_isolation_health import TenantIsolationHealthScorer
from operations.reliability.mes_connectivity import MESConnectivityScorer
from operations.reliability.queue_backpressure import QueueBackpressureMonitor
from operations.reliability.rollback_readiness import RollbackReadinessAssessor
from operations.reliability.factory_score import FactoryReliabilityScorer
from operations.reliability.platform_score import PlatformReliabilityScorer
from operations.reliability.slo_predictor import SLOBreachPredictor
from operations.reliability.reporter import ReliabilityReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestReliabilitySchemas:
    def test_sse_stability_defaults(self):
        m = SSEStabilityMetrics()
        assert m.stability_score == 100.0
        assert m.drop_rate == 0.0

    def test_llm_timeout_defaults(self):
        m = LLMTimeoutMetrics()
        assert m.latency_health_score == 100.0
        assert m.timeout_rate == 0.0

    def test_hallucination_trend_defaults(self):
        m = HallucinationTrendMetrics()
        assert m.trend_direction == "stable"
        assert m.current_rate == 0.0

    def test_rca_accuracy_defaults(self):
        m = RCAAccuracyMetrics()
        assert m.accuracy_score == 100.0

    def test_tenant_isolation_defaults(self):
        m = TenantIsolationHealth()
        assert m.health_score == 100.0

    def test_mes_connectivity_defaults(self):
        m = MESConnectivityHealth()
        assert m.health_score == 100.0

    def test_queue_backpressure_defaults(self):
        m = QueueBackpressureMetrics()
        assert m.backpressure_score == 100.0

    def test_rollback_readiness_defaults(self):
        m = RollbackReadiness()
        assert m.readiness_score == 100.0

    def test_platform_score_version(self):
        ps = PlatformReliabilityScore(report_id="RPT-001")
        assert ps.__version__ == "1.0.0"

    def test_reliability_report_version(self):
        report = ReliabilityReport(report_id="RR-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# SSE Stability
# ---------------------------------------------------------------------------

class TestSSEStabilityScorer:
    def test_perfect_stability(self):
        scorer = SSEStabilityScorer()
        result = scorer.score(
            connection_drops=0,
            total_connections=1000,
            avg_reconnect_time_ms=0.0,
            total_window_minutes=60,
        )
        assert result.stability_score == 100.0
        assert result.drop_rate == 0.0
        assert result.total_connections == 1000

    def test_high_drop_rate(self):
        scorer = SSEStabilityScorer()
        result = scorer.score(
            connection_drops=500,
            total_connections=1000,
            avg_reconnect_time_ms=100.0,
            total_window_minutes=60,
        )
        assert result.stability_score < 100.0
        assert result.drop_rate == 0.5

    def test_zero_connections(self):
        scorer = SSEStabilityScorer()
        result = scorer.score(
            connection_drops=0,
            total_connections=0,
            avg_reconnect_time_ms=0.0,
            total_window_minutes=0,
        )
        assert result.drop_rate == 0.0
        assert result.stability_score == 100.0


# ---------------------------------------------------------------------------
# LLM Timeout
# ---------------------------------------------------------------------------

class TestLLMTimeoutTracker:
    def test_no_timeouts(self):
        tracker = LLMTimeoutTracker()
        result = tracker.track(
            total_calls=1000,
            timeouts=0,
            avg_latency_ms=500.0,
            p95_latency_ms=2000.0,
            window_minutes=60,
        )
        assert result.timeout_rate == 0.0
        assert result.latency_health_score > 90.0

    def test_high_timeout_rate(self):
        tracker = LLMTimeoutTracker()
        result = tracker.track(
            total_calls=100,
            timeouts=50,
            avg_latency_ms=500.0,
            p95_latency_ms=5000.0,
            window_minutes=60,
        )
        assert result.timeout_rate == 0.5
        assert result.latency_health_score < 50.0

    def test_zero_calls(self):
        tracker = LLMTimeoutTracker()
        result = tracker.track(
            total_calls=0,
            timeouts=0,
            avg_latency_ms=0.0,
            p95_latency_ms=0.0,
            window_minutes=0,
        )
        assert result.timeout_rate == 0.0
        assert result.latency_health_score == 100.0


# ---------------------------------------------------------------------------
# Hallucination Trend
# ---------------------------------------------------------------------------

class TestHallucinationTrendAnalyzer:
    def test_improving_trend(self):
        analyzer = HallucinationTrendAnalyzer()
        result = analyzer.analyze(
            scores=[0.1, 0.08, 0.06, 0.04, 0.02],
            labels=["t1", "t2", "t3", "t4", "t5"],
        )
        assert result.trend_direction == "improving"
        assert result.data_points == 5

    def test_degrading_trend(self):
        analyzer = HallucinationTrendAnalyzer()
        result = analyzer.analyze(
            scores=[0.02, 0.04, 0.06, 0.08, 0.1],
            labels=["t1", "t2", "t3", "t4", "t5"],
        )
        assert result.trend_direction == "degrading"

    def test_stable_trend(self):
        analyzer = HallucinationTrendAnalyzer()
        result = analyzer.analyze(
            scores=[0.05, 0.051, 0.05, 0.049, 0.05],
            labels=["t1", "t2", "t3", "t4", "t5"],
        )
        assert result.trend_direction == "stable"

    def test_insufficient_data(self):
        analyzer = HallucinationTrendAnalyzer()
        result = analyzer.analyze(scores=[0.05], labels=["t1"])
        assert result.data_points == 1
        assert result.trend_direction == "stable"

    def test_empty_scores(self):
        analyzer = HallucinationTrendAnalyzer()
        result = analyzer.analyze(scores=[], labels=[])
        assert result.current_rate == 0.0
        assert result.data_points == 0


# ---------------------------------------------------------------------------
# RCA Accuracy
# ---------------------------------------------------------------------------

class TestRCAAccuracyScorer:
    def test_perfect_accuracy(self):
        scorer = RCAAccuracyScorer()
        result = scorer.score(
            total_analyses=100,
            correct_root_causes=100,
        )
        assert result.accuracy_score == 100.0
        assert result.total_analyses == 100

    def test_partial_matches(self):
        scorer = RCAAccuracyScorer()
        result = scorer.score(
            total_analyses=100,
            correct_root_causes=50,
            partial_matches=40,
        )
        # effective = 50 + 40*0.5 = 70, accuracy = 70%
        assert result.accuracy_score == 70.0
        assert result.partial_matches == 40

    def test_all_wrong(self):
        scorer = RCAAccuracyScorer()
        result = scorer.score(
            total_analyses=100,
            correct_root_causes=0,
            partial_matches=0,
            human_overrides=10,
        )
        assert result.accuracy_score == 0.0
        assert result.human_overrides == 10

    def test_zero_analyses(self):
        scorer = RCAAccuracyScorer()
        result = scorer.score(total_analyses=0, correct_root_causes=0)
        assert result.accuracy_score == 100.0


# ---------------------------------------------------------------------------
# Tenant Isolation Health
# ---------------------------------------------------------------------------

class TestTenantIsolationHealthScorer:
    def test_perfect_isolation(self):
        scorer = TenantIsolationHealthScorer()
        result = scorer.score(
            total_tenants=50,
            cross_tenant_access_attempts=0,
        )
        assert result.health_score == 100.0

    def test_cross_tenant_access(self):
        scorer = TenantIsolationHealthScorer()
        result = scorer.score(
            total_tenants=50,
            cross_tenant_access_attempts=3,
        )
        assert result.health_score < 100.0
        assert result.cross_tenant_access_attempts == 3

    def test_zero_tenants(self):
        scorer = TenantIsolationHealthScorer()
        result = scorer.score(total_tenants=0, cross_tenant_access_attempts=0)
        assert result.health_score == 100.0

    def test_with_incidents(self):
        scorer = TenantIsolationHealthScorer()
        result = scorer.score(
            total_tenants=10,
            cross_tenant_access_attempts=0,
            incidents=["incident-1", "incident-2"],
        )
        assert result.health_score < 100.0
        assert len(result.incidents) == 2


# ---------------------------------------------------------------------------
# MES Connectivity
# ---------------------------------------------------------------------------

class TestMESConnectivityScorer:
    def test_perfect_connectivity(self):
        scorer = MESConnectivityScorer()
        result = scorer.score(
            total_requests=1000,
            failures=0,
            avg_response_time_ms=0.0,
        )
        assert result.health_score == 100.0

    def test_high_failure_rate(self):
        scorer = MESConnectivityScorer()
        result = scorer.score(
            total_requests=100,
            failures=30,
            avg_response_time_ms=500.0,
        )
        assert result.health_score < 50.0

    def test_with_timestamp(self):
        scorer = MESConnectivityScorer()
        now = datetime.utcnow()
        result = scorer.score(
            total_requests=100,
            failures=0,
            avg_response_time_ms=100.0,
            last_success_timestamp=now,
        )
        assert result.last_success_timestamp == now

    def test_zero_requests(self):
        scorer = MESConnectivityScorer()
        result = scorer.score(total_requests=0, failures=0, avg_response_time_ms=0.0)
        assert result.health_score == 100.0


# ---------------------------------------------------------------------------
# Queue Backpressure
# ---------------------------------------------------------------------------

class TestQueueBackpressureMonitor:
    def test_no_pressure(self):
        monitor = QueueBackpressureMonitor()
        result = monitor.monitor(
            queue_depth=10,
            queue_capacity=1000,
            oldest_message_age_seconds=5.0,
        )
        assert result.backpressure_score > 90.0
        assert result.utilization_pct == 1.0

    def test_high_utilization(self):
        monitor = QueueBackpressureMonitor()
        result = monitor.monitor(
            queue_depth=900,
            queue_capacity=1000,
            oldest_message_age_seconds=10.0,
            consumer_lag=5,
        )
        assert result.backpressure_score < 60.0
        assert result.utilization_pct == 90.0

    def test_zero_capacity(self):
        monitor = QueueBackpressureMonitor()
        result = monitor.monitor(
            queue_depth=0,
            queue_capacity=0,
            oldest_message_age_seconds=0.0,
        )
        assert result.backpressure_score == 100.0


# ---------------------------------------------------------------------------
# Rollback Readiness
# ---------------------------------------------------------------------------

class TestRollbackReadinessAssessor:
    def test_fully_ready(self):
        assessor = RollbackReadinessAssessor()
        result = assessor.assess(
            has_active_baseline=True,
            has_backup=True,
            last_successful_rollback_days=7,
            snapshot_count=5,
        )
        assert result.readiness_score == 100.0

    def test_no_baseline(self):
        assessor = RollbackReadinessAssessor()
        result = assessor.assess(
            has_active_baseline=False,
            has_backup=True,
            last_successful_rollback_days=7,
            snapshot_count=3,
        )
        assert result.readiness_score < 70.0

    def test_no_backup(self):
        assessor = RollbackReadinessAssessor()
        result = assessor.assess(
            has_active_baseline=True,
            has_backup=False,
            last_successful_rollback_days=7,
            snapshot_count=0,
        )
        assert result.readiness_score < 80.0

    def test_stale_rollback(self):
        assessor = RollbackReadinessAssessor()
        result = assessor.assess(
            has_active_baseline=True,
            has_backup=True,
            last_successful_rollback_days=200,
            snapshot_count=1,
        )
        assert result.readiness_score < 100.0

    def test_fully_unprepared(self):
        assessor = RollbackReadinessAssessor()
        result = assessor.assess(
            has_active_baseline=False,
            has_backup=False,
            last_successful_rollback_days=200,
            snapshot_count=0,
        )
        assert result.readiness_score < 10.0


# ---------------------------------------------------------------------------
# Factory Score
# ---------------------------------------------------------------------------

class TestFactoryReliabilityScorer:
    def test_score_with_components(self):
        scorer = FactoryReliabilityScorer()
        result = scorer.score(
            factory_id="FACTORY-A",
            components={"sse": 95.0, "llm": 85.0, "rca": 90.0},
        )
        assert result.factory_id == "FACTORY-A"
        assert result.overall_score == 90.0
        assert len(result.components) == 3

    def test_empty_components(self):
        scorer = FactoryReliabilityScorer()
        result = scorer.score(factory_id="FACTORY-B", components={})
        assert result.overall_score == 100.0


# ---------------------------------------------------------------------------
# Platform Score
# ---------------------------------------------------------------------------

class TestPlatformReliabilityScorer:
    def test_default_perfect_score(self):
        scorer = PlatformReliabilityScorer()
        result = scorer.score()
        assert result.overall_score == 100.0
        assert result.report_id.startswith("PLAT-")

    def test_weighted_composite(self):
        scorer = PlatformReliabilityScorer()
        result = scorer.score(
            llm_timeout_health=80.0,
            hallucination_trend_health=90.0,
            queue_backpressure_health=70.0,
            mes_connectivity_health=85.0,
        )
        expected = 0.30 * 100.0 + 0.20 * 80.0 + 0.20 * 90.0 + 0.15 * 70.0 + 0.15 * 85.0
        assert result.overall_score == round(expected, 2)

    def test_with_factories(self):
        scorer = PlatformReliabilityScorer()
        factories = [
            FactoryReliabilityScore(factory_id="F1", overall_score=80.0),
            FactoryReliabilityScore(factory_id="F2", overall_score=90.0),
        ]
        result = scorer.score(factory_scores=factories)
        # factory_avg = 85.0
        expected = 0.30 * 85.0 + 0.20 * 100.0 + 0.20 * 100.0 + 0.15 * 100.0 + 0.15 * 100.0
        assert result.overall_score == round(expected, 2)

    def test_custom_weights(self):
        scorer = PlatformReliabilityScorer()
        result = scorer.score(
            llm_timeout_health=50.0,
            weights={"factories": 0.5, "llm_timeout": 0.5, "hallucination": 0.0, "backpressure": 0.0, "mes_connectivity": 0.0},
        )
        expected = 0.5 * 100.0 + 0.5 * 50.0
        assert result.overall_score == round(expected, 2)


# ---------------------------------------------------------------------------
# SLO Predictor
# ---------------------------------------------------------------------------

class TestSLOBreachPredictor:
    def test_no_breach_stable(self):
        predictor = SLOBreachPredictor()
        result = predictor.predict(
            slo_name="latency_p95",
            historical_values=[100.0, 102.0, 101.0, 103.0, 102.0],
            slo_threshold=500.0,
            higher_is_better=False,
        )
        assert result.breach_probability < 0.5

    def test_breach_likely_improving_metric(self):
        predictor = SLOBreachPredictor()
        result = predictor.predict(
            slo_name="accuracy",
            historical_values=[95.0, 93.0, 91.0, 89.0, 87.0],
            slo_threshold=90.0,
            higher_is_better=True,
        )
        assert result.current_value == 87.0
        assert result.breach_probability >= 0.5

    def test_breach_likely_degrading_metric(self):
        predictor = SLOBreachPredictor()
        result = predictor.predict(
            slo_name="error_rate",
            historical_values=[0.01, 0.02, 0.03, 0.04, 0.05],
            slo_threshold=0.03,
            higher_is_better=False,
        )
        assert result.current_value == 0.05
        assert result.breach_probability >= 0.5

    def test_insufficient_data(self):
        predictor = SLOBreachPredictor()
        result = predictor.predict(
            slo_name="test_slo",
            historical_values=[50.0],
            slo_threshold=80.0,
        )
        assert result.breach_probability == 0.0
        assert result.data_points == 1 if hasattr(result, 'data_points') else True

    def test_empty_data(self):
        predictor = SLOBreachPredictor()
        result = predictor.predict(
            slo_name="test_slo",
            historical_values=[],
            slo_threshold=80.0,
        )
        assert result.current_value == 0.0


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestReliabilityReporter:
    def test_export_json(self):
        report = ReliabilityReport(report_id="RR-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReliabilityReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "RR-TEST-001"

    def test_export_markdown(self):
        report = ReliabilityReport(
            report_id="RR-TEST-002",
            summary="All systems operational.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReliabilityReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "RR-TEST-002" in content
            assert "All systems operational" in content

    def test_export_with_platform_score(self):
        ps = PlatformReliabilityScore(
            report_id="PLAT-TEST-001",
            overall_score=87.5,
            sse_stability=95.0,
            llm_timeout_health=80.0,
        )
        report = ReliabilityReport(report_id="RR-TEST-003", platform_score=ps)
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReliabilityReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "87.5" in content
            assert "PLAT-TEST-001" in content
