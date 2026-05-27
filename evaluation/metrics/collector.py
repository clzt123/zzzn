"""evaluation/metrics/collector.py — thread-safe Prometheus metrics collector for benchmark runs"""
from __future__ import annotations

import threading
from typing import Literal

from evaluation.schemas import BenchmarkReport

_prometheus_available = False
try:
    from prometheus_client import Counter, Gauge, Histogram  # type: ignore[import-untyped]

    _prometheus_available = True
except ImportError:
    pass


class _NoopMetric:
    """No-op metric placeholder when prometheus_client is not installed."""
    def __getattr__(self, name: str):
        def _noop(*args, **kwargs):
            pass
        return _noop


class BenchmarkMetricsCollector:
    """Thread-safe singleton that emits Prometheus metrics after benchmark runs.

    Metrics are registered once on first access. Subsequent calls to record_*
    methods update the same metric instances.

    Usage:
        collector = BenchmarkMetricsCollector.get_instance()
        collector.record_benchmark_run(report)
    """

    _instance: BenchmarkMetricsCollector | None = None
    _lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> BenchmarkMetricsCollector:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (for testing)."""
        with cls._lock:
            cls._instance = None

    def _ensure_initialized(self) -> None:
        if hasattr(self, "_run_counter"):
            return

        if _prometheus_available:
            from prometheus_client import REGISTRY

            def _get_or_create(ctor, name, *args, **kwargs):
                try:
                    return ctor(name, *args, **kwargs)
                except ValueError:
                    for collector_name, collector in REGISTRY._names_to_collectors.items():
                        if collector_name == name:
                            return collector
                    return ctor(name, *args, **kwargs)

            self._run_counter = _get_or_create(
                Counter, "rca_benchmark_run_total",
                "Total number of benchmark runs executed",
                ["environment"],
            )
            self._pass_rate_gauge = _get_or_create(
                Gauge, "rca_benchmark_pass_rate",
                "Pass rate of the most recent benchmark run",
            )
            self._hallucination_gauge = _get_or_create(
                Gauge, "rca_hallucination_score",
                "Aggregate hallucination score from most recent run",
            )
            self._citation_gauge = _get_or_create(
                Gauge, "rca_citation_score",
                "Aggregate citation verification score from most recent run",
            )
            self._calibration_ece_gauge = _get_or_create(
                Gauge, "rca_calibration_ece",
                "Expected Calibration Error from most recent run",
            )
            self._regression_detected_gauge = _get_or_create(
                Gauge, "rca_regression_detected",
                "Whether regression was detected (1=yes, 0=no)",
            )
            self._regression_delta_gauge = _get_or_create(
                Gauge, "rca_regression_delta_pct",
                "Maximum regression delta percentage vs baseline",
            )
            self._synthetic_robustness_gauge = _get_or_create(
                Gauge, "rca_synthetic_robustness_score",
                "Synthetic robustness pass rate from most recent run",
            )
            self._quality_gate_status_gauge = _get_or_create(
                Gauge, "rca_quality_gate_overall_status",
                "Overall quality gate status (0=pass, 1=warn, 2=fail)",
            )
            self._latency_histogram = _get_or_create(
                Histogram, "rca_benchmark_latency_ms",
                "Benchmark run latency in milliseconds",
                buckets=[100, 500, 1000, 5000, 10000, 30000, 60000, 120000],
            )
            self._passed_cases_gauge = _get_or_create(
                Gauge, "rca_benchmark_passed_cases",
                "Number of passed cases in most recent run",
            )
            self._failed_cases_gauge = _get_or_create(
                Gauge, "rca_benchmark_failed_cases",
                "Number of failed cases in most recent run",
            )
        else:
            noop = _NoopMetric()
            self._run_counter = noop
            self._pass_rate_gauge = noop
            self._hallucination_gauge = noop
            self._citation_gauge = noop
            self._calibration_ece_gauge = noop
            self._regression_detected_gauge = noop
            self._regression_delta_gauge = noop
            self._synthetic_robustness_gauge = noop
            self._quality_gate_status_gauge = noop
            self._latency_histogram = noop
            self._passed_cases_gauge = noop
            self._failed_cases_gauge = noop

    def record_benchmark_run(
        self,
        report: BenchmarkReport,
        *,
        environment: str = "staging",
        synthetic_robustness: float = 0.0,
        quality_gate_status: Literal["pass", "warn", "fail"] = "pass",
        latency_ms: float = 0.0,
    ) -> None:
        """Record all metrics after a benchmark run completes.

        Args:
            report: The benchmark report with aggregate scores.
            environment: Deployment environment (staging/production).
            synthetic_robustness: Synthetic robustness pass rate.
            quality_gate_status: Overall quality gate result.
            latency_ms: Total benchmark run duration in milliseconds.
        """
        self._ensure_initialized()

        self._run_counter.labels(environment=environment).inc()

        self._pass_rate_gauge.set(report.pass_rate)
        self._hallucination_gauge.set(report.aggregate_hallucination_score)
        self._citation_gauge.set(report.aggregate_citation_score)
        self._calibration_ece_gauge.set(report.aggregate_calibration.ece)

        regression_detected = 0
        regression_delta = 0.0
        if report.regression and report.regression.regressions_detected:
            regression_detected = 1
            deltas = [
                abs(m.get("delta_pct", 0.0))
                for m in report.regression.degraded_metrics
            ]
            regression_delta = max(deltas) if deltas else 0.0

        self._regression_detected_gauge.set(regression_detected)
        self._regression_delta_gauge.set(regression_delta)
        self._synthetic_robustness_gauge.set(synthetic_robustness)

        status_map = {"pass": 0, "warn": 1, "fail": 2}
        self._quality_gate_status_gauge.set(status_map.get(quality_gate_status, 0))

        if latency_ms > 0:
            self._latency_histogram.observe(latency_ms)

        self._passed_cases_gauge.set(report.passed_cases)
        self._failed_cases_gauge.set(report.failed_cases)
