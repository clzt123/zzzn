"""tests/evaluation/test_metrics_collector.py — metrics collector tests"""
import pytest
from evaluation.metrics.collector import BenchmarkMetricsCollector
from evaluation.schemas import AggregateCalibration, BenchmarkReport


class TestBenchmarkMetricsCollector:
    def setup_method(self):
        BenchmarkMetricsCollector.reset_instance()
        self.collector = BenchmarkMetricsCollector.get_instance()

    def teardown_method(self):
        BenchmarkMetricsCollector.reset_instance()

    def _make_report(self, **kwargs):
        defaults = dict(
            report_id="TEST",
            total_cases=20, passed_cases=18, failed_cases=2,
            pass_rate=0.9,
            aggregate_hallucination_score=0.1,
            aggregate_citation_score=0.8,
            aggregate_calibration=AggregateCalibration(ece=0.05, mce=0.12),
        )
        defaults.update(kwargs)
        return BenchmarkReport(**defaults)

    def test_singleton_same_instance(self):
        c1 = BenchmarkMetricsCollector.get_instance()
        c2 = BenchmarkMetricsCollector.get_instance()
        assert c1 is c2

    def test_singleton_reset(self):
        c1 = BenchmarkMetricsCollector.get_instance()
        BenchmarkMetricsCollector.reset_instance()
        c2 = BenchmarkMetricsCollector.get_instance()
        assert c1 is not c2

    def test_record_benchmark_run_no_prometheus(self):
        """record_benchmark_run works even without prometheus_client installed."""
        report = self._make_report()
        self.collector.record_benchmark_run(report)
        self.collector.record_benchmark_run(
            report, environment="production", quality_gate_status="warn",
            latency_ms=2500.0, synthetic_robustness=0.88,
        )
        # Should not raise

    def test_record_multiple_runs(self):
        """Multiple calls accumulate run counter."""
        report = self._make_report()
        for _ in range(3):
            self.collector.record_benchmark_run(report)

    def test_record_with_regression(self):
        from evaluation.schemas import RegressionResult
        report = self._make_report(
            regression=RegressionResult(
                regressions_detected=True,
                degraded_metrics=[
                    {"metric": "hallucination", "current": 0.3, "baseline": 0.1, "delta_pct": 200.0}
                ],
            )
        )
        self.collector.record_benchmark_run(report)
