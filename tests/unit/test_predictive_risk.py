"""tests/unit/test_predictive_risk.py — tests for predictive risk engine"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from risk.predictive.schemas import (
    CascadingEnterpriseRisk,
    RegionalInstabilityForecast,
    VendorDependencyRisk,
    GovernanceDriftRisk,
    OperationalSaturationForecast,
    ReliabilityCollapsePrediction,
    EnterpriseRiskReport,
)
from risk.predictive.cascading_predictor import CascadingEnterpriseRiskPredictor
from risk.predictive.instability_forecaster import RegionalInstabilityForecaster
from risk.predictive.vendor_risk_analyzer import VendorDependencyRiskAnalyzer
from risk.predictive.governance_drift_detector import GovernanceDriftRiskDetector
from risk.predictive.saturation_forecaster import OperationalSaturationForecaster
from risk.predictive.collapse_predictor import ReliabilityCollapsePredictor
from risk.predictive.risk_score_calculator import EnterpriseRiskScoreCalculator
from risk.predictive.engine import PredictiveRiskEngine
from risk.predictive.reporter import PredictiveRiskReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestPredictiveRiskSchemas:
    def test_cascading_defaults(self):
        c = CascadingEnterpriseRisk(risk_id="CR-001")
        assert c.probability_of_cascade == 0.0
        assert c.estimated_blast_radius == 0

    def test_instability_defaults(self):
        f = RegionalInstabilityForecast(forecast_id="IF-001")
        assert f.instability_score == 0.0
        assert f.forecast_horizon_hours == 24

    def test_vendor_defaults(self):
        v = VendorDependencyRisk(risk_id="VR-001")
        assert v.single_point_of_failure is False

    def test_drift_defaults(self):
        d = GovernanceDriftRisk(risk_id="GD-001")
        assert d.drift_direction == "stable"

    def test_report_version(self):
        report = EnterpriseRiskReport(report_id="RP-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# CascadingEnterpriseRiskPredictor
# ---------------------------------------------------------------------------

class TestCascadingEnterpriseRiskPredictor:
    def test_predict(self):
        predictor = CascadingEnterpriseRiskPredictor()
        result = predictor.predict({
            "source_domain": "payment", "risk_level": 70.0,
            "dependencies": {"payment": ["fulfillment", "notification"], "fulfillment": ["inventory"]},
        })
        assert result["probability_of_cascade"] > 0
        assert result["estimated_blast_radius"] >= 1
        assert len(result["mitigation_options"]) > 0

    def test_to_schema(self):
        predictor = CascadingEnterpriseRiskPredictor()
        result = predictor.predict({"source_domain": "auth", "risk_level": 30.0})
        schema = predictor.to_schema(result)
        assert isinstance(schema, CascadingEnterpriseRisk)


# ---------------------------------------------------------------------------
# RegionalInstabilityForecaster
# ---------------------------------------------------------------------------

class TestRegionalInstabilityForecaster:
    def test_forecast(self):
        forecaster = RegionalInstabilityForecaster()
        result = forecaster.forecast({
            "region_id": "us-east", "incident_rate": 8.0,
            "error_budget_burn_pct": 60.0, "change_failure_rate": 12.0,
            "dependency_health": 70.0,
        })
        assert result["instability_score"] > 20
        assert len(result["contributing_factors"]) > 0

    def test_to_schema(self):
        forecaster = RegionalInstabilityForecaster()
        result = forecaster.forecast({"region_id": "eu-west"})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, RegionalInstabilityForecast)


# ---------------------------------------------------------------------------
# VendorDependencyRiskAnalyzer
# ---------------------------------------------------------------------------

class TestVendorDependencyRiskAnalyzer:
    def test_analyze_spof(self):
        analyzer = VendorDependencyRiskAnalyzer()
        result = analyzer.analyze({
            "vendor_name": "CloudX", "dependency_depth": 2,
            "alternative_vendors": [], "sla_pct": 99.0, "incident_history": 3,
        })
        assert result["single_point_of_failure"] is True
        assert result["risk_score"] > 0

    def test_analyze_with_alternatives(self):
        analyzer = VendorDependencyRiskAnalyzer()
        result = analyzer.analyze({
            "vendor_name": "CloudY", "dependency_depth": 1,
            "alternative_vendors": ["CloudZ"], "sla_pct": 99.99, "incident_history": 0,
        })
        assert result["single_point_of_failure"] is False
        assert result["risk_score"] < 20

    def test_to_schema(self):
        analyzer = VendorDependencyRiskAnalyzer()
        result = analyzer.analyze({"vendor_name": "TestVendor", "sla_pct": 99.0})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, VendorDependencyRisk)


# ---------------------------------------------------------------------------
# GovernanceDriftRiskDetector
# ---------------------------------------------------------------------------

class TestGovernanceDriftRiskDetector:
    def test_detect_drift(self):
        detector = GovernanceDriftRiskDetector()
        result = detector.detect({
            "policy_area": "data-privacy",
            "current_compliance_pct": 90.0, "baseline_compliance_pct": 98.0,
        })
        assert result["drift_direction"] == "loosening"
        assert result["compliance_gap_pct"] > 0

    def test_to_schema(self):
        detector = GovernanceDriftRiskDetector()
        result = detector.detect({"policy_area": "security", "current_compliance_pct": 95.0, "baseline_compliance_pct": 95.0})
        schema = detector.to_schema(result)
        assert isinstance(schema, GovernanceDriftRisk)


# ---------------------------------------------------------------------------
# OperationalSaturationForecaster
# ---------------------------------------------------------------------------

class TestOperationalSaturationForecaster:
    def test_forecast(self):
        forecaster = OperationalSaturationForecaster()
        result = forecaster.forecast({
            "resource_type": "database-connections",
            "current_utilization_pct": 85.0, "monthly_growth_pct": 10.0, "max_capacity": 100.0,
        })
        assert result["headroom_pct"] > 0
        assert "URGENT" in result["scaling_recommendation"]

    def test_to_schema(self):
        forecaster = OperationalSaturationForecaster()
        result = forecaster.forecast({"resource_type": "cpu", "current_utilization_pct": 50.0})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, OperationalSaturationForecast)


# ---------------------------------------------------------------------------
# ReliabilityCollapsePredictor
# ---------------------------------------------------------------------------

class TestReliabilityCollapsePredictor:
    def test_predict(self):
        predictor = ReliabilityCollapsePredictor()
        result = predictor.predict({
            "system_component": "cache-layer",
            "error_rate": 8.0, "latency_p99_ms": 1500.0,
            "error_budget_remaining_pct": 10.0, "mtbf_hours": 80.0,
        })
        assert result["collapse_probability"] > 50
        assert len(result["leading_indicators"]) > 0

    def test_to_schema(self):
        predictor = ReliabilityCollapsePredictor()
        result = predictor.predict({"system_component": "db", "error_rate": 1.0})
        schema = predictor.to_schema(result)
        assert isinstance(schema, ReliabilityCollapsePrediction)


# ---------------------------------------------------------------------------
# EnterpriseRiskScoreCalculator
# ---------------------------------------------------------------------------

class TestEnterpriseRiskScoreCalculator:
    def test_calculate(self):
        calculator = EnterpriseRiskScoreCalculator()
        result = calculator.calculate({
            "cascading": 60.0, "instability": 40.0, "vendor": 30.0,
            "governance_drift": 20.0, "saturation": 50.0, "collapse": 70.0,
        })
        assert result["overall_risk_score"] > 0
        assert result["severity"] in ("low", "medium", "high", "critical")
        assert result["dominant_risk"] != "none"


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestPredictiveRiskEngine:
    def test_singleton(self):
        e1 = PredictiveRiskEngine.get_instance()
        e2 = PredictiveRiskEngine.get_instance()
        assert e1 is e2
        PredictiveRiskEngine.reset_instance()

    def test_assess(self):
        engine = PredictiveRiskEngine()
        report = engine.assess(data={
            "cascading_data": {"source_domain": "payment", "risk_level": 60.0, "dependencies": {"payment": ["fulfillment"]}},
            "instability_data": {"region_id": "us-east", "incident_rate": 5.0, "error_budget_burn_pct": 40.0},
            "vendor_data": {"vendor_name": "CloudX", "dependency_depth": 2, "alternative_vendors": [], "sla_pct": 99.0, "incident_history": 2},
            "drift_data": {"policy_area": "security", "current_compliance_pct": 92.0, "baseline_compliance_pct": 98.0},
            "saturation_data": {"resource_type": "cpu", "current_utilization_pct": 80.0, "monthly_growth_pct": 5.0},
            "collapse_data": {"system_component": "api-gateway", "error_rate": 6.0, "error_budget_remaining_pct": 15.0},
        })
        assert isinstance(report, EnterpriseRiskReport)
        assert len(report.cascading_risks) == 1
        assert len(report.instability_forecasts) == 1
        assert len(report.vendor_risks) == 1
        assert len(report.governance_drifts) == 1
        assert len(report.saturation_forecasts) == 1
        assert len(report.collapse_predictions) == 1
        PredictiveRiskEngine.reset_instance()

    def test_assess_empty(self):
        engine = PredictiveRiskEngine()
        report = engine.assess({})
        assert isinstance(report, EnterpriseRiskReport)
        assert report.summary == "No data available"
        PredictiveRiskEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestPredictiveRiskReporter:
    def _make_report(self) -> EnterpriseRiskReport:
        cascading = [CascadingEnterpriseRisk(risk_id="CR-001", source_domain="payment", probability_of_cascade=60.0)]
        return EnterpriseRiskReport(
            report_id="RP-TEST-001",
            cascading_risks=cascading,
            overall_risk_score=45.0,
            summary="Test risk report.",
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PredictiveRiskReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "RP-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PredictiveRiskReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Predictive Risk Report" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PredictiveRiskReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
