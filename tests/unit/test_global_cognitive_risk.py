"""tests/unit/test_global_cognitive_risk.py — tests for global cognitive risk engine"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from risk.global_cognitive.schemas import (
    AIGovernanceCollapseDetection,
    EnterpriseSystemicRisk,
    GeopoliticalDependencyModel,
    GlobalCognitiveRiskReport,
    MitigationStrategyGraph,
    RegulatoryDriftPrediction,
    SovereignInstabilityForecast,
    WorldwideOperationalRisk,
)
from risk.global_cognitive.operational_risk import WorldwideOperationalRiskAnalyzer
from risk.global_cognitive.instability_forecaster import SovereignInstabilityForecaster
from risk.global_cognitive.regulatory_drift import RegulatoryDriftPredictor
from risk.global_cognitive.governance_collapse import AIGovernanceCollapseDetector
from risk.global_cognitive.systemic_risk import EnterpriseSystemicRiskAnalyzer
from risk.global_cognitive.geopolitical_modeler import GeopoliticalDependencyModeler
from risk.global_cognitive.mitigation_grapher import MitigationStrategyGrapher
from risk.global_cognitive.engine import GlobalCognitiveRiskEngine
from risk.global_cognitive.reporter import GlobalCognitiveRiskReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestGlobalCognitiveRiskSchemas:
    def test_worldwide_operational_risk_defaults(self):
        r = WorldwideOperationalRisk(risk_id="RGC-TEST-001")
        assert r.sovereign_risk_index == 0.0
        assert r.affected_regions == []
        assert r.total_exposure_millions == 0.0

    def test_sovereign_instability_defaults(self):
        f = SovereignInstabilityForecast(forecast_id="RGC-SIF-001")
        assert f.instability_score == 0.0
        assert f.forecast_horizon_hours == 24
        assert f.sovereign_region == ""

    def test_regulatory_drift_defaults(self):
        p = RegulatoryDriftPrediction(prediction_id="RGC-RDP-001")
        assert p.drift_direction == "stable"
        assert p.drift_magnitude == 0.0
        assert p.projected_regulatory_cost == 0.0

    def test_ai_governance_collapse_defaults(self):
        d = AIGovernanceCollapseDetection(detection_id="RGC-AIGC-001")
        assert d.governance_stability_score == 100.0
        assert d.collapse_triggers == []
        assert d.time_to_collapse_days == 0.0

    def test_enterprise_systemic_risk_defaults(self):
        r = EnterpriseSystemicRisk(risk_id="RGC-ESR-001")
        assert r.systemic_failure_probability == 0.0
        assert r.correlation_chains == []
        assert r.contagion_vector_count == 0

    def test_geopolitical_dependency_defaults(self):
        m = GeopoliticalDependencyModel(model_id="RGC-GDM-001")
        assert m.risk_exposure_score == 0.0
        assert m.critical_dependencies == []
        assert m.diversification_index == 0.0

    def test_mitigation_strategy_defaults(self):
        g = MitigationStrategyGraph(graph_id="RGC-MSG-001")
        assert g.nodes == []
        assert g.edges == []
        assert g.coverage_pct == 0.0

    def test_report_version(self):
        report = GlobalCognitiveRiskReport(report_id="RGC-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# WorldwideOperationalRiskAnalyzer
# ---------------------------------------------------------------------------

class TestWorldwideOperationalRiskAnalyzer:
    def test_analyze(self):
        analyzer = WorldwideOperationalRiskAnalyzer()
        result = analyzer.analyze({
            "regions": ["us-east", "eu-west", "ap-southeast"],
            "incidents_per_region": {"us-east": 8, "eu-west": 3, "ap-southeast": 12},
            "regulatory_actions": 5,
            "infrastructure_age_years": 7,
        })
        assert result["sovereign_risk_index"] > 0
        assert len(result["affected_regions"]) > 0
        assert len(result["risk_categories"]) > 0

    def test_to_schema(self):
        analyzer = WorldwideOperationalRiskAnalyzer()
        result = analyzer.analyze({"regions": ["us-east"], "incidents_per_region": {"us-east": 2}})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, WorldwideOperationalRisk)


# ---------------------------------------------------------------------------
# SovereignInstabilityForecaster
# ---------------------------------------------------------------------------

class TestSovereignInstabilityForecaster:
    def test_forecast(self):
        forecaster = SovereignInstabilityForecaster()
        result = forecaster.forecast({
            "sovereign_region": "region-alpha",
            "indicators": {
                "political_stability": 25.0,
                "economic_health": 40.0,
                "social_unrest": 20.0,
                "regulatory_volatility": 35.0,
                "infrastructure_resilience": 45.0,
                "international_relations": 55.0,
            },
        })
        assert result["instability_score"] > 30
        assert len(result["contributing_factors"]) > 0

    def test_to_schema(self):
        forecaster = SovereignInstabilityForecaster()
        result = forecaster.forecast({"sovereign_region": "region-beta"})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, SovereignInstabilityForecast)


# ---------------------------------------------------------------------------
# RegulatoryDriftPredictor
# ---------------------------------------------------------------------------

class TestRegulatoryDriftPredictor:
    def test_predict_drift(self):
        predictor = RegulatoryDriftPredictor()
        result = predictor.predict({
            "jurisdiction": "jurisdiction-x",
            "current_compliance_pct": 88.0,
            "baseline_compliance_pct": 98.0,
            "affected_statutes": ["SOX", "GDPR"],
            "legislative_activity_index": 3.0,
        })
        assert result["drift_direction"] == "loosening"
        assert result["drift_magnitude"] > 0
        assert len(result["affected_statutes"]) == 2

    def test_to_schema(self):
        predictor = RegulatoryDriftPredictor()
        result = predictor.predict({"jurisdiction": "jurisdiction-y", "current_compliance_pct": 95.0, "baseline_compliance_pct": 95.0})
        schema = predictor.to_schema(result)
        assert isinstance(schema, RegulatoryDriftPrediction)


# ---------------------------------------------------------------------------
# AIGovernanceCollapseDetector
# ---------------------------------------------------------------------------

class TestAIGovernanceCollapseDetector:
    def test_detect_collapse_risk(self):
        detector = AIGovernanceCollapseDetector()
        result = detector.detect({
            "frameworks": {"EU-AI-Act": 35.0, "US-EO": 60.0},
            "oversight_quality_pct": 30.0,
            "audit_coverage_pct": 25.0,
            "enforcement_strength_pct": 35.0,
        })
        assert result["governance_stability_score"] < 50
        assert len(result["collapse_triggers"]) > 0
        assert len(result["at_risk_frameworks"]) > 0

    def test_to_schema(self):
        detector = AIGovernanceCollapseDetector()
        result = detector.detect({"oversight_quality_pct": 80.0, "audit_coverage_pct": 80.0, "enforcement_strength_pct": 80.0})
        schema = detector.to_schema(result)
        assert isinstance(schema, AIGovernanceCollapseDetection)


# ---------------------------------------------------------------------------
# EnterpriseSystemicRiskAnalyzer
# ---------------------------------------------------------------------------

class TestEnterpriseSystemicRiskAnalyzer:
    def test_analyze(self):
        analyzer = EnterpriseSystemicRiskAnalyzer()
        result = analyzer.analyze({
            "components": ["payment", "fulfillment", "inventory", "notification"],
            "dependencies": {
                "payment": ["fulfillment", "notification"],
                "fulfillment": ["inventory"],
                "inventory": [],
                "notification": [],
            },
            "risk_levels": {"payment": 70.0, "fulfillment": 55.0, "inventory": 30.0, "notification": 20.0},
        })
        assert result["systemic_failure_probability"] > 0
        assert len(result["critical_nodes"]) > 0
        assert len(result["correlation_chains"]) > 0

    def test_to_schema(self):
        analyzer = EnterpriseSystemicRiskAnalyzer()
        result = analyzer.analyze({"components": ["auth"], "dependencies": {}, "risk_levels": {"auth": 10.0}})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, EnterpriseSystemicRisk)


# ---------------------------------------------------------------------------
# GeopoliticalDependencyModeler
# ---------------------------------------------------------------------------

class TestGeopoliticalDependencyModeler:
    def test_model(self):
        modeler = GeopoliticalDependencyModeler()
        result = modeler.model({
            "source_region": "north-america",
            "dependency_graph": {
                "north-america": ["asia-pacific", "europe"],
                "asia-pacific": ["middle-east"],
                "europe": ["africa"],
            },
            "stability_scores": {
                "north-america": 85.0,
                "asia-pacific": 40.0,
                "europe": 75.0,
            },
        })
        assert result["risk_exposure_score"] > 0
        assert len(result["critical_dependencies"]) > 0

    def test_to_schema(self):
        modeler = GeopoliticalDependencyModeler()
        result = modeler.model({"source_region": "europe", "dependency_graph": {}, "stability_scores": {}})
        schema = modeler.to_schema(result)
        assert isinstance(schema, GeopoliticalDependencyModel)


# ---------------------------------------------------------------------------
# MitigationStrategyGrapher
# ---------------------------------------------------------------------------

class TestMitigationStrategyGrapher:
    def test_graph(self):
        grapher = MitigationStrategyGrapher()
        result = grapher.graph({
            "risks": [
                {"id": "risk-A", "severity": 80},
                {"id": "risk-B", "severity": 60},
            ],
            "mitigation_options": {
                "risk-A": ["mitigation-A1", "mitigation-A2"],
                "risk-B": ["mitigation-B1"],
            },
            "cost_estimates": {
                "risk-A-mit-0": 50000.0,
                "risk-A-mit-1": 30000.0,
                "risk-B-mit-0": 20000.0,
            },
        })
        assert len(result["nodes"]) > 0
        assert len(result["edges"]) > 0
        assert result["coverage_pct"] > 0

    def test_to_schema(self):
        grapher = MitigationStrategyGrapher()
        result = grapher.graph({"risks": [], "mitigation_options": {}, "cost_estimates": {}})
        schema = grapher.to_schema(result)
        assert isinstance(schema, MitigationStrategyGraph)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestGlobalCognitiveRiskEngine:
    def test_singleton(self):
        e1 = GlobalCognitiveRiskEngine.get_instance()
        e2 = GlobalCognitiveRiskEngine.get_instance()
        assert e1 is e2
        GlobalCognitiveRiskEngine.reset_instance()

    def test_assess(self):
        engine = GlobalCognitiveRiskEngine()
        report = engine.assess(data={
            "operational_risk_data": {
                "regions": ["us-east", "eu-west"],
                "incidents_per_region": {"us-east": 5, "eu-west": 2},
                "regulatory_actions": 4,
                "infrastructure_age_years": 6,
            },
            "instability_data": {
                "sovereign_region": "region-alpha",
                "indicators": {"political_stability": 30.0, "economic_health": 45.0},
            },
            "regulatory_drift_data": {
                "jurisdiction": "jurisdiction-x",
                "current_compliance_pct": 90.0,
                "baseline_compliance_pct": 98.0,
            },
            "governance_collapse_data": {
                "oversight_quality_pct": 35.0,
                "audit_coverage_pct": 30.0,
                "enforcement_strength_pct": 40.0,
            },
            "systemic_risk_data": {
                "components": ["payment", "fulfillment"],
                "dependencies": {"payment": ["fulfillment"]},
                "risk_levels": {"payment": 65.0, "fulfillment": 50.0},
            },
            "geopolitical_data": {
                "source_region": "north-america",
                "dependency_graph": {"north-america": ["asia-pacific"]},
                "stability_scores": {"asia-pacific": 40.0},
            },
            "mitigation_data": {
                "risks": [{"id": "risk-A", "severity": 80}],
                "mitigation_options": {"risk-A": ["mit-1"]},
                "cost_estimates": {"risk-A-mit-0": 50000.0},
            },
        })
        assert isinstance(report, GlobalCognitiveRiskReport)
        assert len(report.operational_risk_data) == 1
        assert len(report.instability_data) == 1
        assert len(report.regulatory_drift_data) == 1
        assert len(report.governance_collapse_data) == 1
        assert len(report.systemic_risk_data) == 1
        assert len(report.geopolitical_data) == 1
        assert len(report.mitigation_data) == 1
        GlobalCognitiveRiskEngine.reset_instance()

    def test_assess_empty(self):
        engine = GlobalCognitiveRiskEngine()
        report = engine.assess({})
        assert isinstance(report, GlobalCognitiveRiskReport)
        assert report.summary == "No data available"
        GlobalCognitiveRiskEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestGlobalCognitiveRiskReporter:
    def _make_report(self) -> GlobalCognitiveRiskReport:
        operational = [WorldwideOperationalRisk(
            risk_id="RGC-WOR-001",
            sovereign_risk_index=65.0,
            affected_regions=["us-east", "eu-west"],
        )]
        instability = [SovereignInstabilityForecast(
            forecast_id="RGC-SIF-001",
            sovereign_region="region-alpha",
            instability_score=55.0,
        )]
        return GlobalCognitiveRiskReport(
            report_id="RGC-TEST-001",
            operational_risk_data=operational,
            instability_data=instability,
            overall_risk_score=48.0,
            summary="Test global cognitive risk report.",
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalCognitiveRiskReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "RGC-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalCognitiveRiskReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Global Cognitive Risk Report" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalCognitiveRiskReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Global Cognitive Risk Report" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalCognitiveRiskReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
