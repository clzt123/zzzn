"""tests/evaluation/test_drift.py — tests for adaptive drift detection"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timedelta

import pytest

from evaluation.drift.schemas import (
    AggregatedDriftReport,
    AnomalyScore,
    DriftAlert,
    EmbeddingDriftResult,
    HallucinationDriftResult,
    PromptBehaviorDrift,
    RollingWindowConfig,
    SeasonalBaseline,
    TenantDriftSnapshot,
    ToolSelectionDrift,
)
from evaluation.drift.anomaly import AnomalyScorer
from evaluation.drift.embedding import EmbeddingDriftDetector
from evaluation.drift.hallucination import HallucinationDriftDetector
from evaluation.drift.rca_degradation import RCADegradationScorer
from evaluation.drift.prompt_behavior import PromptBehaviorDriftDetector
from evaluation.drift.tool_selection import ToolSelectionDriftDetector
from evaluation.drift.tenant import TenantDriftDetector
from evaluation.drift.window import RollingWindowAnalyzer
from evaluation.drift.seasonal import SeasonalBaselineModeler
from evaluation.drift.aggregator import DriftAggregator
from evaluation.drift.reporter import DriftReporter


class TestAnomalyScorer:
    def test_z_score_normal(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        z = AnomalyScorer.z_score(values, 3.0)
        assert abs(z) < 0.01

    def test_z_score_outlier(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        z = AnomalyScorer.z_score(values, 10.0)
        assert z > 2.0

    def test_z_score_single_value(self):
        z = AnomalyScorer.z_score([5.0], 5.0)
        assert z == 0.0

    def test_iqr_outlier_detected(self):
        values = [1.0, 2.0, 3.0, 4.0, 100.0]
        assert AnomalyScorer.iqr_outlier(values, 100.0)

    def test_iqr_no_outlier(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        assert not AnomalyScorer.iqr_outlier(values, 3.0)

    def test_combined_score_normal(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        score = AnomalyScorer.combined_score(values, 3.0)
        assert not score.is_anomaly

    def test_combined_score_anomaly(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        score = AnomalyScorer.combined_score(values, 50.0)
        assert score.is_anomaly


class TestEmbeddingDriftDetector:
    def test_no_drift_identical(self):
        ref = {"a": [1.0, 0.0, 0.0], "b": [0.0, 1.0, 0.0]}
        detector = EmbeddingDriftDetector(ref, threshold=0.85)
        result = detector.detect(ref)
        assert not result.drift_detected
        assert result.mean_similarity > 0.99

    def test_drift_detected(self):
        ref = {"a": [1.0, 0.0, 0.0]}
        cur = {"a": [0.0, 1.0, 0.0]}
        detector = EmbeddingDriftDetector(ref, threshold=0.9)
        result = detector.detect(cur)
        assert result.drift_detected
        assert result.cosine_similarities["a"] < 0.1

    def test_missing_key_flagged(self):
        ref = {"a": [1.0, 0.0, 0.0], "b": [0.0, 1.0, 0.0]}
        cur = {"a": [1.0, 0.0, 0.0]}
        detector = EmbeddingDriftDetector(ref, threshold=0.85)
        result = detector.detect(cur)
        assert "b" in result.flagged_keys

    def test_empty(self):
        detector = EmbeddingDriftDetector({})
        result = detector.detect({})
        assert not result.drift_detected


class TestHallucinationDriftDetector:
    def test_no_drift_stable(self):
        detector = HallucinationDriftDetector(acceleration_threshold=0.01)
        series = [0.10, 0.10, 0.11, 0.10, 0.10]
        labels = [f"run_{i}" for i in range(len(series))]
        result = detector.detect(series, labels)
        assert not result.drift_detected

    def test_acceleration_detected(self):
        detector = HallucinationDriftDetector(acceleration_threshold=0.01)
        series = [0.10, 0.12, 0.15, 0.20, 0.30]
        labels = [f"run_{i}" for i in range(len(series))]
        result = detector.detect(series, labels)
        assert result.drift_detected
        assert len(result.acceleration_points) > 0

    def test_insufficient_data(self):
        detector = HallucinationDriftDetector()
        result = detector.detect([0.1, 0.2], ["a", "b"])
        assert not result.drift_detected
        assert result.current_slope == 0.0


class TestRCADegradationScorer:
    def test_no_degradation(self):
        scorer = RCADegradationScorer()
        score = scorer.score([0.9, 0.9, 0.9], [0.1, 0.1, 0.1], [0.8, 0.8, 0.8])
        assert score == 0.0

    def test_pass_rate_drop(self):
        scorer = RCADegradationScorer()
        score = scorer.score([0.95, 0.90, 0.70], [0.1, 0.1, 0.1], [0.8, 0.8, 0.8])
        assert score > 0.0

    def test_hallucination_spike(self):
        scorer = RCADegradationScorer()
        score = scorer.score([0.9, 0.9, 0.9], [0.05, 0.10, 0.40], [0.8, 0.8, 0.8])
        assert score > 0.0

    def test_empty_series(self):
        scorer = RCADegradationScorer()
        score = scorer.score([], [], [])
        assert score == 0.0


class TestPromptBehaviorDrift:
    def test_no_drift_similar(self):
        detector = PromptBehaviorDriftDetector(threshold=0.3)
        historical = [[1.0, 0.0], [1.1, 0.1], [0.9, -0.1]]
        current = [1.0, 0.0]
        result = detector.detect(historical, current)
        assert not result.drift_detected

    def test_drift_detected(self):
        detector = PromptBehaviorDriftDetector(threshold=0.1)
        historical = [[1.0, 0.0], [1.0, 0.1], [0.9, 0.0]]
        current = [5.0, 5.0]
        result = detector.detect(historical, current)
        assert result.drift_detected
        assert result.shift_magnitude > 0

    def test_empty_historical(self):
        detector = PromptBehaviorDriftDetector()
        result = detector.detect([], [1.0, 0.0])
        assert not result.drift_detected


class TestToolSelectionDrift:
    def test_no_drift_identical(self):
        detector = ToolSelectionDriftDetector(threshold=0.2)
        dist = {"tool_a": 0.5, "tool_b": 0.5}
        result = detector.detect(dist, dist)
        assert not result.drift_detected
        assert result.js_divergence < 0.01

    def test_drift_new_tool(self):
        detector = ToolSelectionDriftDetector(threshold=0.2)
        historical = {"tool_a": 1.0}
        current = {"tool_a": 0.5, "tool_b": 0.5}
        result = detector.detect(historical, current)
        assert result.drift_detected
        assert "tool_b" in result.added_tools

    def test_drift_removed_tool(self):
        detector = ToolSelectionDriftDetector(threshold=0.2)
        historical = {"tool_a": 0.5, "tool_b": 0.5}
        current = {"tool_a": 1.0}
        result = detector.detect(historical, current)
        assert "tool_b" in result.removed_tools


class TestTenantDrift:
    def test_no_drift_stable(self):
        detector = TenantDriftDetector()
        historical = [10.0, 11.0, 10.0, 11.0, 10.0]
        result = detector.detect("lonhua", "pass_rate", historical, 10.5)
        assert not result.drift_detected

    def test_drift_detected(self):
        detector = TenantDriftDetector()
        historical = [10.0, 11.0, 10.0, 11.0, 10.0]
        result = detector.detect("lonhua", "pass_rate", historical, 5.0)
        assert result.drift_detected
        assert result.deviation < 0

    def test_empty_historical(self):
        detector = TenantDriftDetector()
        result = detector.detect("lonhua", "pass_rate", [], 10.0)
        assert result.current_value == 10.0
        assert not result.drift_detected


class TestRollingWindowAnalyzer:
    def test_compute_windows(self):
        config = RollingWindowConfig(window_size_hours=2, stride_hours=1, min_data_points=2)
        analyzer = RollingWindowAnalyzer(config)
        now = datetime.utcnow()
        timestamps = [now + timedelta(hours=i) for i in range(6)]
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        windows = analyzer.compute_windows(timestamps, values)
        assert len(windows) > 0
        for w in windows:
            assert w.mean > 0

    def test_insufficient_data(self):
        config = RollingWindowConfig(window_size_hours=24, stride_hours=1, min_data_points=100)
        analyzer = RollingWindowAnalyzer(config)
        now = datetime.utcnow()
        windows = analyzer.compute_windows([now], [1.0])
        assert len(windows) == 0


class TestSeasonalBaselineModeler:
    def test_build_model(self):
        historical = [
            {"hour": 9, "day_of_week": 0, "value": 0.15},
            {"hour": 9, "day_of_week": 0, "value": 0.17},
            {"hour": 14, "day_of_week": 2, "value": 0.20},
        ]
        baseline = SeasonalBaselineModeler.build_model(historical)
        assert baseline.training_points == 3
        assert 9 in baseline.hour_of_day_means
        assert baseline.hour_of_day_means[9] == pytest.approx(0.16, 0.01)

    def test_compare_no_anomaly(self):
        historical = [
            {"hour": 9, "day_of_week": 0, "value": 0.15},
            {"hour": 9, "day_of_week": 0, "value": 0.17},
        ]
        baseline = SeasonalBaselineModeler.build_model(historical)
        current = {"hour": 9, "day_of_week": 0, "value": 0.16}
        score = SeasonalBaselineModeler.compare(current, baseline)
        assert not score.is_anomaly


class TestDriftAggregator:
    def test_run_all_empty(self):
        agg = DriftAggregator()
        report = agg.run_all()
        assert report.report_id.startswith("DRIFT-")
        assert "No significant drift" in report.summary

    def test_run_with_embedding(self):
        agg = DriftAggregator()
        emb = {"a": [1.0, 0.0], "b": [0.0, 1.0]}
        report = agg.run_all(embedding_current=emb)
        assert report.embedding_drift is not None
        assert not report.embedding_drift.drift_detected

    def test_run_with_hallucination(self):
        agg = DriftAggregator()
        series = [0.10, 0.12, 0.15, 0.20, 0.30]
        labels = [f"run_{i}" for i in range(len(series))]
        report = agg.run_all(hallucination_series=series, hallucination_labels=labels)
        assert report.hallucination_drift is not None

    def test_run_with_rca_degradation(self):
        agg = DriftAggregator()
        report = agg.run_all(
            pass_rate_series=[0.95, 0.90, 0.70],
            hallucination_series=[0.10, 0.12, 0.15],
            citation_series=[0.80, 0.75, 0.60],
        )
        assert report.rca_degradation > 0.0

    def test_run_with_tenant(self):
        agg = DriftAggregator()
        report = agg.run_all(tenant_data=[
            {"tenant_id": "lonhua", "metric_name": "pass_rate", "historical_values": [10.0, 11.0, 10.0], "current_value": 5.0},
        ])
        assert len(report.tenant_drifts) == 1
        assert report.tenant_drifts[0].tenant_id == "lonhua"


class TestDriftReporter:
    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp(prefix="drift_reporter_test_")

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_export_json(self):
        reporter = DriftReporter(output_dir=self.tmpdir)
        report = AggregatedDriftReport(report_id="DRIFT-TEST-001", summary="All clear")
        path = reporter.export_json(report)
        assert os.path.exists(path)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        assert data["report_id"] == "DRIFT-TEST-001"

    def test_export_markdown(self):
        reporter = DriftReporter(output_dir=self.tmpdir)
        report = AggregatedDriftReport(report_id="DRIFT-TEST-002", summary="Test summary")
        path = reporter.export_markdown(report)
        assert os.path.exists(path)
        with open(path, encoding="utf-8") as f:
            content = f.read()
        assert "DRIFT-TEST-002" in content
        assert "Test summary" in content

    def test_export_with_alerts(self):
        reporter = DriftReporter(output_dir=self.tmpdir)
        report = AggregatedDriftReport(
            report_id="DRIFT-TEST-003",
            summary="Alert test",
            alerts=[DriftAlert(alert_id="A1", detector="embedding", severity="warning", message="Test alert")],
        )
        path = reporter.export_markdown(report)
        with open(path, encoding="utf-8") as f:
            content = f.read()
        assert "WARNING" in content
        assert "Test alert" in content


class TestDriftSchemas:
    def test_rolling_window_config_defaults(self):
        config = RollingWindowConfig()
        assert config.window_size_hours == 24
        assert config.stride_hours == 1
        assert config.min_data_points == 5

    def test_anomaly_score_defaults(self):
        score = AnomalyScore()
        assert score.z_score == 0.0
        assert not score.is_anomaly

    def test_aggregated_drift_report_version(self):
        report = AggregatedDriftReport(report_id="TEST-001")
        assert report.__version__ == "1.0.0"

    def test_drift_alert_severity(self):
        alert = DriftAlert(alert_id="A1", detector="test", severity="critical")
        assert alert.severity == "critical"
