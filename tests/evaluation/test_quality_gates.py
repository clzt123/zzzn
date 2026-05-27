"""tests/evaluation/test_quality_gates.py — quality gates schema + engine tests"""
import pytest
from evaluation.quality_gates.schemas import (
    EnvironmentThresholds,
    GateComparison,
    GateName,
    GateThresholds,
    QualityGateReport,
    QualityGateResult,
)
from evaluation.quality_gates.engine import QualityGateEngine
from evaluation.quality_gates.thresholds import (
    STAGING_THRESHOLDS,
    PRODUCTION_THRESHOLDS,
    get_thresholds,
)
from evaluation.schemas import (
    AggregateCalibration,
    BenchmarkReport,
    RegressionResult,
)


class TestGateThresholds:
    def test_valid_threshold(self):
        gt = GateThresholds(
            gate_name="test_gate", warning=0.5, critical=0.8, comparison=GateComparison.GT
        )
        assert gt.gate_name == "test_gate"
        assert gt.warning == 0.5
        assert gt.critical == 0.8

    def test_lt_evaluate_pass(self):
        gt = GateThresholds(
            gate_name="citation", warning=0.6, critical=0.4, comparison=GateComparison.LT
        )
        assert gt.evaluate(0.9) == "pass"

    def test_lt_evaluate_warn(self):
        gt = GateThresholds(
            gate_name="citation", warning=0.6, critical=0.4, comparison=GateComparison.LT
        )
        assert gt.evaluate(0.5) == "warn"

    def test_lt_evaluate_fail(self):
        gt = GateThresholds(
            gate_name="citation", warning=0.6, critical=0.4, comparison=GateComparison.LT
        )
        assert gt.evaluate(0.3) == "fail"

    def test_lt_strict_boundary(self):
        """LT uses strict < so value exactly at critical passes the fail check."""
        gt = GateThresholds(
            gate_name="bool_gate", warning=1.0, critical=1.0, comparison=GateComparison.LT
        )
        assert gt.evaluate(1.0) == "pass"  # 1.0 < 1.0 is False, not fail
        assert gt.evaluate(0.0) == "fail"  # 0.0 < 1.0 is True, fail

    def test_gt_evaluate_pass(self):
        gt = GateThresholds(
            gate_name="hallucination", warning=0.3, critical=0.4, comparison=GateComparison.GT
        )
        assert gt.evaluate(0.1) == "pass"

    def test_gt_evaluate_warn(self):
        gt = GateThresholds(
            gate_name="hallucination", warning=0.3, critical=0.4, comparison=GateComparison.GT
        )
        assert gt.evaluate(0.35) == "warn"

    def test_gt_evaluate_fail(self):
        gt = GateThresholds(
            gate_name="hallucination", warning=0.3, critical=0.4, comparison=GateComparison.GT
        )
        assert gt.evaluate(0.5) == "fail"

    def test_lte_evaluate_inclusive(self):
        gt = GateThresholds(
            gate_name="gte_test", warning=0.5, critical=0.5, comparison=GateComparison.LTE
        )
        assert gt.evaluate(0.5) == "fail"  # inclusive

    def test_gte_evaluate_inclusive(self):
        gt = GateThresholds(
            gate_name="gte_test", warning=0.5, critical=0.5, comparison=GateComparison.GTE
        )
        assert gt.evaluate(0.5) == "fail"  # inclusive


class TestQualityGateResult:
    def test_result_creation(self):
        threshold = GateThresholds(
            gate_name="test", warning=0.5, critical=0.8, comparison=GateComparison.GT
        )
        result = QualityGateResult(
            gate_name="test", value=0.3, threshold=threshold, status="pass"
        )
        assert result.gate_name == "test"
        assert result.value == 0.3
        assert result.status == "pass"

    def test_result_with_metadata(self):
        threshold = GateThresholds(
            gate_name="test", warning=0.5, critical=0.8, comparison=GateComparison.GT
        )
        result = QualityGateResult(
            gate_name="test", value=0.3, threshold=threshold, status="pass",
            message="all good", metadata={"cases": 10},
        )
        assert result.message == "all good"
        assert result.metadata["cases"] == 10


class TestQualityGateReport:
    def test_report_creation(self):
        report = QualityGateReport(
            report_id="GATE-R1", environment="staging", overall_status="pass"
        )
        assert report.report_id == "GATE-R1"
        assert report.environment == "staging"
        assert report.overall_status == "pass"
        assert report.gates == []

    def test_report_version(self):
        report = QualityGateReport(
            report_id="GATE-R1", environment="staging", overall_status="pass"
        )
        assert report.__version__ == "1.0.0"


class TestEnvironmentThresholds:
    def test_staging_thresholds_loaded(self):
        assert STAGING_THRESHOLDS.environment == "staging"
        assert STAGING_THRESHOLDS.hallucination_rate.gate_name == "hallucination_rate"
        assert STAGING_THRESHOLDS.citation_verification_rate.gate_name == "citation_verification_rate"

    def test_production_thresholds_loaded(self):
        assert PRODUCTION_THRESHOLDS.environment == "production"
        assert PRODUCTION_THRESHOLDS.hallucination_rate.critical < STAGING_THRESHOLDS.hallucination_rate.critical

    def test_get_thresholds_default(self):
        assert get_thresholds("staging").environment == "staging"
        assert get_thresholds("unknown").environment == "staging"

    def test_get_thresholds_production(self):
        assert get_thresholds("production").environment == "production"

    def test_all_five_gates_present(self):
        for thresholds in (STAGING_THRESHOLDS, PRODUCTION_THRESHOLDS):
            assert thresholds.hallucination_rate is not None
            assert thresholds.citation_verification_rate is not None
            assert thresholds.regression_score is not None
            assert thresholds.synthetic_robustness_score is not None
            assert thresholds.tenant_isolation_verification is not None


class TestQualityGateEngine:
    def _make_report(self, **kwargs):
        defaults = dict(
            report_id="RCA-TEST",
            total_cases=20, passed_cases=18, failed_cases=2,
            pass_rate=0.9, aggregate_hallucination_score=0.1,
            aggregate_citation_score=0.75,
            aggregate_calibration=AggregateCalibration(ece=0.04, mce=0.08),
        )
        defaults.update(kwargs)
        return BenchmarkReport(**defaults)

    def test_all_gates_pass(self):
        engine = QualityGateEngine("staging")
        report = self._make_report()
        gate_report = engine.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        assert gate_report.overall_status == "pass"

    def test_hallucination_fails(self):
        engine = QualityGateEngine("staging")
        report = self._make_report(aggregate_hallucination_score=0.4)
        gate_report = engine.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        assert gate_report.overall_status == "fail"
        halluc_gate = [g for g in gate_report.gates if g.gate_name == GateName.HALLUCINATION_RATE][0]
        assert halluc_gate.status == "fail"

    def test_tenant_isolation_fails(self):
        engine = QualityGateEngine("staging")
        report = self._make_report()
        gate_report = engine.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=False
        )
        tenant_gate = [g for g in gate_report.gates if g.gate_name == GateName.TENANT_ISOLATION_VERIFICATION][0]
        assert tenant_gate.status == "fail"
        assert tenant_gate.value == 0.0

    def test_regression_gate_triggered(self):
        engine = QualityGateEngine("staging")
        report = self._make_report(
            regression=RegressionResult(
                regressions_detected=True,
                degraded_metrics=[
                    {"metric": "hallucination", "current": 0.3, "baseline": 0.1, "delta_pct": 200.0}
                ],
            )
        )
        gate_report = engine.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        reg_gate = [g for g in gate_report.gates if g.gate_name == GateName.REGRESSION_SCORE][0]
        assert reg_gate.status == "fail"

    def test_production_stricter_than_staging(self):
        staging = QualityGateEngine("staging")
        prod = QualityGateEngine("production")
        # borderline hallucination score
        report = self._make_report(aggregate_hallucination_score=0.22)
        staging_result = staging.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        prod_result = prod.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        # production should be at least as strict as staging
        halluc_staging = [g for g in staging_result.gates if g.gate_name == GateName.HALLUCINATION_RATE][0]
        halluc_prod = [g for g in prod_result.gates if g.gate_name == GateName.HALLUCINATION_RATE][0]
        assert halluc_staging.status == "pass"  # 0.22 < 0.25 staging warning
        assert halluc_prod.status == "warn"  # 0.22 > 0.20 production warning

    def test_overall_warn_when_no_fails(self):
        engine = QualityGateEngine("staging")
        report = self._make_report(aggregate_hallucination_score=0.28)
        gate_report = engine.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        assert gate_report.overall_status == "warn"

    def test_all_five_gates_in_report(self):
        engine = QualityGateEngine("staging")
        report = self._make_report()
        gate_report = engine.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        gate_names = {g.gate_name for g in gate_report.gates}
        expected = {e.value for e in GateName}
        assert gate_names == expected

    def test_report_generation_has_summary(self):
        engine = QualityGateEngine("staging")
        report = self._make_report()
        gate_report = engine.evaluate(
            report, synthetic_robustness=0.85, tenant_isolation_passed=True
        )
        assert "PASS" in gate_report.summary
        assert "staging" in gate_report.summary
