"""evaluation/quality_gates/engine.py — evaluates quality gates against benchmark reports"""
from __future__ import annotations

from datetime import datetime, timezone

from evaluation.quality_gates.schemas import (
    EnvironmentThresholds,
    GateName,
    QualityGateReport,
    QualityGateResult,
)
from evaluation.quality_gates.thresholds import get_thresholds
from evaluation.schemas import BenchmarkReport


class QualityGateEngine:
    """Evaluates quality gates against a BenchmarkReport.

    Usage:
        engine = QualityGateEngine("production")
        gate_report = engine.evaluate(benchmark_report, synthetic_robustness=0.85)
    """

    def __init__(self, environment: str = "staging"):
        self.environment = environment
        self.thresholds: EnvironmentThresholds = get_thresholds(environment)

    def evaluate(
        self,
        report: BenchmarkReport,
        *,
        synthetic_robustness: float = 0.0,
        tenant_isolation_passed: bool = True,
    ) -> QualityGateReport:
        """Evaluate all quality gates against a benchmark report.

        Args:
            report: The BenchmarkReport to evaluate.
            synthetic_robustness: Pass rate on synthetic/generated cases (0-1).
            tenant_isolation_passed: Whether tenant isolation verification passed.

        Returns:
            QualityGateReport with per-gate results and overall status.
        """
        gates: list[QualityGateResult] = []

        gates.append(self._evaluate_hallucination(report))
        gates.append(self._evaluate_citation(report))
        gates.append(self._evaluate_regression(report))
        gates.append(self._evaluate_synthetic_robustness(synthetic_robustness))
        gates.append(self._evaluate_tenant_isolation(tenant_isolation_passed))

        overall_status = self._compute_overall(gates)
        summary = self._build_summary(gates, overall_status)

        return QualityGateReport(
            report_id=f"GATE-{report.report_id}",
            generated_at=datetime.now(timezone.utc),
            benchmark_report_id=report.report_id,
            environment=self.environment,
            gates=gates,
            overall_status=overall_status,
            summary=summary,
        )

    def _evaluate_hallucination(self, report: BenchmarkReport) -> QualityGateResult:
        threshold = self.thresholds.hallucination_rate
        value = report.aggregate_hallucination_score
        status = threshold.evaluate(value)
        return QualityGateResult(
            gate_name=GateName.HALLUCINATION_RATE,
            value=value,
            threshold=threshold,
            status=status,
            message=(
                f"Hallucination score {value:.3f} "
                f"(critical={threshold.critical}, warning={threshold.warning}): {status.upper()}"
            ),
            metadata={
                "failed_cases": report.failed_cases,
                "total_cases": report.total_cases,
            },
        )

    def _evaluate_citation(self, report: BenchmarkReport) -> QualityGateResult:
        threshold = self.thresholds.citation_verification_rate
        value = report.aggregate_citation_score
        status = threshold.evaluate(value)
        return QualityGateResult(
            gate_name=GateName.CITATION_VERIFICATION_RATE,
            value=value,
            threshold=threshold,
            status=status,
            message=(
                f"Citation verification score {value:.3f} "
                f"(critical={threshold.critical}, warning={threshold.warning}): {status.upper()}"
            ),
        )

    def _evaluate_regression(self, report: BenchmarkReport) -> QualityGateResult:
        threshold = self.thresholds.regression_score
        value = 0.0
        if report.regression and report.regression.regressions_detected:
            deltas = [
                abs(m.get("delta_pct", 0.0))
                for m in report.regression.degraded_metrics
            ]
            value = max(deltas) if deltas else 0.0

        status = threshold.evaluate(value)
        return QualityGateResult(
            gate_name=GateName.REGRESSION_SCORE,
            value=value,
            threshold=threshold,
            status=status,
            message=(
                f"Regression score {value:.1f}% "
                f"(critical={threshold.critical}%, warning={threshold.warning}%): {status.upper()}"
            ),
            metadata={
                "regressions_detected": (
                    report.regression.regressions_detected if report.regression else False
                ),
                "degraded_metrics": (
                    report.regression.degraded_metrics if report.regression else []
                ),
            },
        )

    def _evaluate_synthetic_robustness(
        self, score: float
    ) -> QualityGateResult:
        threshold = self.thresholds.synthetic_robustness_score
        status = threshold.evaluate(score)
        return QualityGateResult(
            gate_name=GateName.SYNTHETIC_ROBUSTNESS_SCORE,
            value=score,
            threshold=threshold,
            status=status,
            message=(
                f"Synthetic robustness score {score:.3f} "
                f"(critical={threshold.critical}, warning={threshold.warning}): {status.upper()}"
            ),
        )

    def _evaluate_tenant_isolation(
        self, passed: bool
    ) -> QualityGateResult:
        threshold = self.thresholds.tenant_isolation_verification
        value = 1.0 if passed else 0.0
        status = threshold.evaluate(value)
        return QualityGateResult(
            gate_name=GateName.TENANT_ISOLATION_VERIFICATION,
            value=value,
            threshold=threshold,
            status=status,
            message=(
                f"Tenant isolation {'passed' if passed else 'failed'}: {status.upper()}"
            ),
        )

    def _compute_overall(
        self, gates: list[QualityGateResult]
    ) -> str:
        statuses = [g.status for g in gates]
        if "fail" in statuses:
            return "fail"
        if "warn" in statuses:
            return "warn"
        return "pass"

    def _build_summary(
        self, gates: list[QualityGateResult], overall: str
    ) -> str:
        passed = sum(1 for g in gates if g.status == "pass")
        warned = sum(1 for g in gates if g.status == "warn")
        failed = sum(1 for g in gates if g.status == "fail")
        return (
            f"Quality Gates [{self.environment}]: {overall.upper()} "
            f"({passed} passed, {warned} warned, {failed} failed)"
        )
