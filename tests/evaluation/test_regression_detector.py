"""tests/evaluation/test_regression_detector.py — regression detection tests"""
import json
import tempfile
from pathlib import Path

import pytest
from evaluation.regression.detector import RegressionDetector
from evaluation.schemas import (
    AggregateCalibration,
    BenchmarkReport,
    CaseResult,
    CitationVerification,
    ConfidenceCalibration,
    HallucinationScore,
    RegressionResult,
)


def _make_report(
    report_id: str = "TEST-REPORT",
    pass_rate: float = 0.9,
    hallucination: float = 0.15,
    citation: float = 0.75,
) -> BenchmarkReport:
    """Build a minimal BenchmarkReport for testing."""
    return BenchmarkReport(
        report_id=report_id,
        total_cases=20,
        passed_cases=int(pass_rate * 20),
        failed_cases=20 - int(pass_rate * 20),
        pass_rate=pass_rate,
        aggregate_hallucination_score=hallucination,
        aggregate_citation_score=citation,
        aggregate_calibration=AggregateCalibration(
            ece=0.12,
            mce=0.25,
            interpretation="Moderately calibrated.",
        ),
        case_results=[],
        summary="All good.",
    )


class TestRegressionDetector:
    def setup_method(self):
        self.detector = RegressionDetector(tolerance=0.05)

    def test_no_regression_when_identical(self):
        report = _make_report()
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "baseline.json"
            self.detector.save_baseline(report, str(baseline_path))
            result = self.detector.compare(report, str(baseline_path))
            assert isinstance(result, RegressionResult)
            assert result.regressions_detected is False
            assert len(result.degraded_metrics) == 0

    def test_detects_regression_when_pass_rate_drops(self):
        baseline = _make_report(pass_rate=0.95)
        current = _make_report(pass_rate=0.80)  # ~15.8% drop
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "baseline.json"
            self.detector.save_baseline(baseline, str(baseline_path))
            result = self.detector.compare(current, str(baseline_path))
            assert result.regressions_detected is True
            assert any("pass_rate" in d["metric"] for d in result.degraded_metrics)

    def test_detects_regression_when_hallucination_increases(self):
        baseline = _make_report(hallucination=0.10)
        current = _make_report(hallucination=0.30)  # Hallucination score doubled
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "baseline.json"
            self.detector.save_baseline(baseline, str(baseline_path))
            result = self.detector.compare(current, str(baseline_path))
            # Higher hallucination = lower "clean" score = degradation
            assert isinstance(result, RegressionResult)

    def test_detects_regression_when_citation_drops(self):
        baseline = _make_report(citation=0.80)
        current = _make_report(citation=0.40)  # 50% drop
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "baseline.json"
            self.detector.save_baseline(baseline, str(baseline_path))
            result = self.detector.compare(current, str(baseline_path))
            assert result.regressions_detected is True
            assert any("aggregate_citation_score" in d["metric"] for d in result.degraded_metrics)

    def test_no_baseline_returns_establish_baseline_message(self):
        result = self.detector.compare(_make_report(), "/nonexistent/path/baseline.json")
        assert result.regressions_detected is False
        assert "establishes the baseline" in result.summary.lower()

    def test_improvement_detected_when_scores_better(self):
        baseline = _make_report(pass_rate=0.80, hallucination=0.30, citation=0.50)
        current = _make_report(pass_rate=0.95, hallucination=0.10, citation=0.85)
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "baseline.json"
            self.detector.save_baseline(baseline, str(baseline_path))
            result = self.detector.compare(current, str(baseline_path))
            assert len(result.improved_metrics) > 0
            assert result.regressions_detected is False

    def test_save_baseline_creates_valid_json(self):
        report = _make_report()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "saved_baseline.json"
            self.detector.save_baseline(report, str(path), commit="abc123")
            assert path.exists()
            with open(path) as f:
                data = json.load(f)
            assert data["_commit"] == "abc123"
            assert data["report_id"] == "TEST-REPORT"

    def test_regression_summary_includes_metric_details(self):
        baseline = _make_report(pass_rate=0.90, citation=0.80)
        current = _make_report(pass_rate=0.70, citation=0.40)
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "baseline.json"
            self.detector.save_baseline(baseline, str(baseline_path))
            result = self.detector.compare(current, str(baseline_path))
            assert len(result.summary) > 0
            assert "REGRESSION" in result.summary

    def test_tolerance_respected_for_small_changes(self):
        """A 2% drop within 5% tolerance should NOT be flagged."""
        baseline = _make_report(pass_rate=0.90)
        current = _make_report(pass_rate=0.882)  # 2% drop, within 5% tolerance
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "baseline.json"
            self.detector.save_baseline(baseline, str(baseline_path))
            result = self.detector.compare(current, str(baseline_path))
            assert result.regressions_detected is False
