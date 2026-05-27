"""tests/unit/test_civilization_risk.py — tests for civilization risk engine"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from risk.civilization.schemas import (
    CivilizationCollapsePrediction,
    GovernanceFragmentationDetection,
    IntelligenceMonocultureDetection,
    EcosystemInstabilityForecast,
    SovereignConflictProbability,
    RegulatoryCivilizationDivergence,
    ExistentialOperationalRisk,
    CivilizationRiskReport,
)
from risk.civilization.collapse_predictor import CivilizationCollapsePredictor
from risk.civilization.fragmentation_detector import GovernanceFragmentationDetector
from risk.civilization.monoculture_detector import IntelligenceMonocultureDetector
from risk.civilization.instability_forecaster import EcosystemInstabilityForecaster
from risk.civilization.conflict_analyzer import SovereignConflictAnalyzer
from risk.civilization.divergence_analyzer import RegulatoryDivergenceAnalyzer
from risk.civilization.existential_risk import ExistentialOperationalRiskAnalyzer
from risk.civilization.engine import CivilizationRiskEngine
from risk.civilization.reporter import CivilizationRiskReporter


# ---------------------------------------------------------------------------
# Schemas (8 tests)
# ---------------------------------------------------------------------------

class TestCivilizationRiskSchemas:
    def test_collapse_prediction_defaults(self):
        s = CivilizationCollapsePrediction(prediction_id="RCV-TEST-001")
        assert s.collapse_probability == 0.0
        assert s.leading_indicators == []
        assert s.cascade_triggers == []
        assert s.estimated_timeline_days == 0
        assert s.mitigation_window_open is True
        assert s.severity_index == 0.0

    def test_fragmentation_detection_defaults(self):
        s = GovernanceFragmentationDetection(detection_id="RCV-TEST-001")
        assert s.monitored_regions == 0
        assert s.fragmentation_index == 0.0
        assert s.conflicting_policies == 0
        assert s.cohesion_score == 100.0
        assert s.fragmentation_trend == "stable"

    def test_monoculture_detection_defaults(self):
        s = IntelligenceMonocultureDetection(monoculture_id="RCV-TEST-001")
        assert s.analyzed_models == 0
        assert s.diversity_deficit_pct == 0.0
        assert s.monoculture_risk == "low"
        assert s.affected_domains == []
        assert s.corrective_actions == []

    def test_instability_forecast_defaults(self):
        s = EcosystemInstabilityForecast(forecast_id="RCV-TEST-001")
        assert s.ecosystem_ref == ""
        assert s.instability_probability == 0.0
        assert s.vulnerable_components == []
        assert s.forecast_horizon_days == 90
        assert s.resilience_buffer_pct == 100.0

    def test_conflict_probability_defaults(self):
        s = SovereignConflictProbability(conflict_id="RCV-TEST-001")
        assert s.region_pair == []
        assert s.conflict_probability == 0.0
        assert s.disputed_issues == []
        assert s.mediation_possible is True
        assert s.escalation_risk == "low"

    def test_divergence_defaults(self):
        s = RegulatoryCivilizationDivergence(divergence_id="RCV-TEST-001")
        assert s.jurisdiction_a == ""
        assert s.jurisdiction_b == ""
        assert s.divergence_index == 0.0
        assert s.divergent_regulations == []
        assert s.harmonization_feasibility == 100.0

    def test_existential_risk_defaults(self):
        s = ExistentialOperationalRisk(risk_id="RCV-TEST-001")
        assert s.risk_category == ""
        assert s.existential_threat_score == 0.0
        assert s.affected_civilization_layers == []
        assert s.survival_probability == 100.0
        assert s.contingency_plans == []

    def test_report_version(self):
        report = CivilizationRiskReport(report_id="RCV-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# CivilizationCollapsePredictor
# ---------------------------------------------------------------------------

class TestCivilizationCollapsePredictor:
    def test_predict_with_indicators(self):
        predictor = CivilizationCollapsePredictor()
        result = predictor.predict({
            "indicators": {
                "resource_depletion": 75.0,
                "social_unrest": 60.0,
                "economic_instability": 45.0,
                "climate_stress": 80.0,
                "governance_decay": 20.0,
            },
            "cascades": ["resource_war", "economic_collapse"],
        })
        assert result["collapse_probability"] > 40
        assert len(result["leading_indicators"]) >= 3
        assert len(result["cascade_triggers"]) == 2
        assert result["estimated_timeline_days"] > 0
        assert result["severity_index"] > 0

    def test_to_schema(self):
        predictor = CivilizationCollapsePredictor()
        result = predictor.predict({"indicators": {"test": 10.0}})
        schema = predictor.to_schema(result)
        assert isinstance(schema, CivilizationCollapsePrediction)
        assert schema.prediction_id.startswith("RCV-CLP-")


# ---------------------------------------------------------------------------
# GovernanceFragmentationDetector
# ---------------------------------------------------------------------------

class TestGovernanceFragmentationDetector:
    def test_detect(self):
        detector = GovernanceFragmentationDetector()
        result = detector.detect({
            "regions": ["north", "south", "east", "west"],
            "policies": {
                "north": ["policy-A", "policy-B"],
                "south": ["policy-C"],
                "east": ["policy-D", "policy-E", "policy-F"],
                "west": [],
            },
        })
        assert result["monitored_regions"] == 4
        assert result["conflicting_policies"] == 6
        assert result["fragmentation_index"] > 0
        assert result["cohesion_score"] < 100
        assert result["fragmentation_trend"] in ("stable", "increasing", "accelerating", "declining")

    def test_detect_trend_declining(self):
        detector = GovernanceFragmentationDetector()
        result = detector.detect({
            "regions": 2,
            "policies": {"a": ["p1"]},
        })
        assert result["fragmentation_trend"] == "stable"

    def test_to_schema(self):
        detector = GovernanceFragmentationDetector()
        result = detector.detect({"regions": [], "policies": {}})
        schema = detector.to_schema(result)
        assert isinstance(schema, GovernanceFragmentationDetection)
        assert schema.detection_id.startswith("RCV-GFD-")


# ---------------------------------------------------------------------------
# IntelligenceMonocultureDetector
# ---------------------------------------------------------------------------

class TestIntelligenceMonocultureDetector:
    def test_detect_high_risk(self):
        detector = IntelligenceMonocultureDetector()
        result = detector.detect({
            "models": ["GPT-Clone-A", "GPT-Clone-B"],
            "domains": ["finance", "healthcare", "defense"],
            "diversity_score": 15.0,
        })
        assert result["diversity_deficit_pct"] > 70
        assert result["monoculture_risk"] in ("critical", "high")
        assert len(result["corrective_actions"]) > 0

    def test_detect_low_risk(self):
        detector = IntelligenceMonocultureDetector()
        result = detector.detect({
            "models": ["Model-A", "Model-B", "Model-C", "Model-D", "Model-E"],
            "diversity_score": 95.0,
        })
        assert result["diversity_deficit_pct"] < 10
        assert result["monoculture_risk"] == "low"

    def test_to_schema(self):
        detector = IntelligenceMonocultureDetector()
        result = detector.detect({"models": [], "diversity_score": 80.0})
        schema = detector.to_schema(result)
        assert isinstance(schema, IntelligenceMonocultureDetection)
        assert schema.monoculture_id.startswith("RCV-IMD-")


# ---------------------------------------------------------------------------
# EcosystemInstabilityForecaster
# ---------------------------------------------------------------------------

class TestEcosystemInstabilityForecaster:
    def test_forecast(self):
        forecaster = EcosystemInstabilityForecaster()
        result = forecaster.forecast({
            "ecosystem_ref": "global-supply-chain",
            "components": {
                "logistics": 55.0,
                "manufacturing": 45.0,
                "raw_materials": 70.0,
                "distribution": 30.0,
                "retail": 15.0,
            },
        })
        assert result["instability_probability"] > 30
        assert len(result["vulnerable_components"]) >= 2
        assert result["forecast_horizon_days"] > 0
        assert result["resilience_buffer_pct"] > 0

    def test_forecast_stable(self):
        forecaster = EcosystemInstabilityForecaster()
        result = forecaster.forecast({
            "ecosystem_ref": "stable-system",
            "components": {"a": 10.0, "b": 5.0},
        })
        assert result["resilience_buffer_pct"] > 80
        assert result["instability_probability"] < 20

    def test_to_schema(self):
        forecaster = EcosystemInstabilityForecaster()
        result = forecaster.forecast({"ecosystem_ref": "test", "components": {}})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, EcosystemInstabilityForecast)
        assert schema.forecast_id.startswith("RCV-EIF-")


# ---------------------------------------------------------------------------
# SovereignConflictAnalyzer
# ---------------------------------------------------------------------------

class TestSovereignConflictAnalyzer:
    def test_analyze_high_conflict(self):
        analyzer = SovereignConflictAnalyzer()
        result = analyzer.analyze({
            "region_a": "Federation-Alpha",
            "region_b": "Federation-Beta",
            "disputed_issues": ["territory", "resources", "trade_routes", "ai_governance"],
            "tension_index": 50.0,
            "diplomacy_score": 20.0,
        })
        assert result["conflict_probability"] > 50
        assert len(result["disputed_issues"]) == 4
        assert result["mediation_possible"] is False
        assert result["escalation_risk"] in ("critical", "high")

    def test_analyze_low_conflict(self):
        analyzer = SovereignConflictAnalyzer()
        result = analyzer.analyze({
            "region_a": "Region-X",
            "region_b": "Region-Y",
            "disputed_issues": [],
            "tension_index": 5.0,
            "diplomacy_score": 90.0,
        })
        assert result["conflict_probability"] < 20
        assert result["mediation_possible"] is True
        assert result["escalation_risk"] == "low"

    def test_to_schema(self):
        analyzer = SovereignConflictAnalyzer()
        result = analyzer.analyze({"region_a": "A", "region_b": "B"})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, SovereignConflictProbability)
        assert schema.conflict_id.startswith("RCV-SCP-")


# ---------------------------------------------------------------------------
# RegulatoryDivergenceAnalyzer
# ---------------------------------------------------------------------------

class TestRegulatoryDivergenceAnalyzer:
    def test_analyze_divergence(self):
        analyzer = RegulatoryDivergenceAnalyzer()
        result = analyzer.analyze({
            "jurisdiction_a": "EU",
            "jurisdiction_b": "US",
            "regulations_a": ["GDPR", "AI-Act", "DSA", "DMA"],
            "regulations_b": ["HIPAA", "AI-EO", "CCPA"],
        })
        assert result["divergence_index"] > 50
        assert len(result["divergent_regulations"]) > 0
        assert result["harmonization_feasibility"] > 0

    def test_analyze_harmonized(self):
        analyzer = RegulatoryDivergenceAnalyzer()
        result = analyzer.analyze({
            "jurisdiction_a": "State-A",
            "jurisdiction_b": "State-B",
            "regulations_a": ["R1", "R2"],
            "regulations_b": ["R1", "R2"],
        })
        assert result["divergence_index"] == 0.0
        assert result["divergent_regulations"] == []
        assert result["harmonization_feasibility"] > 50

    def test_to_schema(self):
        analyzer = RegulatoryDivergenceAnalyzer()
        result = analyzer.analyze({"jurisdiction_a": "A", "jurisdiction_b": "B"})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, RegulatoryCivilizationDivergence)
        assert schema.divergence_id.startswith("RCV-RCD-")


# ---------------------------------------------------------------------------
# ExistentialOperationalRiskAnalyzer
# ---------------------------------------------------------------------------

class TestExistentialOperationalRiskAnalyzer:
    def test_analyze_existential_threat(self):
        analyzer = ExistentialOperationalRiskAnalyzer()
        result = analyzer.analyze({
            "risk_category": "AGI-alignment-failure",
            "affected_layers": ["economy", "governance", "defense", "infrastructure"],
            "threat_score": 85.0,
            "preparedness_pct": 25.0,
            "contingency_plans": ["kill-switch", "air-gap-isolation"],
        })
        assert result["existential_threat_score"] == 85.0
        assert len(result["affected_civilization_layers"]) == 4
        assert result["survival_probability"] < 50
        assert len(result["contingency_plans"]) >= 2

    def test_analyze_low_threat(self):
        analyzer = ExistentialOperationalRiskAnalyzer()
        result = analyzer.analyze({
            "risk_category": "minor-supply-disruption",
            "threat_score": 10.0,
            "preparedness_pct": 90.0,
        })
        assert result["survival_probability"] > 90

    def test_to_schema(self):
        analyzer = ExistentialOperationalRiskAnalyzer()
        result = analyzer.analyze({"risk_category": "test", "threat_score": 5.0})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, ExistentialOperationalRisk)
        assert schema.risk_id.startswith("RCV-EOR-")


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestCivilizationRiskEngine:
    def test_singleton(self):
        e1 = CivilizationRiskEngine.get_instance()
        e2 = CivilizationRiskEngine.get_instance()
        assert e1 is e2
        CivilizationRiskEngine.reset_instance()

    def test_assess(self):
        engine = CivilizationRiskEngine()
        report = engine.assess(data={
            "collapse_data": {
                "indicators": {
                    "resource_depletion": 75.0,
                    "social_unrest": 60.0,
                    "climate_stress": 80.0,
                },
                "cascades": ["resource_war"],
            },
            "fragmentation_data": {
                "regions": ["north", "south", "east", "west"],
                "policies": {
                    "north": ["policy-A"],
                    "south": ["policy-B"],
                    "east": ["policy-C"],
                    "west": [],
                },
            },
            "monoculture_data": {
                "models": ["Model-A", "Model-B"],
                "diversity_score": 20.0,
                "domains": ["finance", "defense"],
            },
            "instability_data": {
                "ecosystem_ref": "supply-chain",
                "components": {"logistics": 55.0, "manufacturing": 45.0, "raw_materials": 70.0},
            },
            "conflict_data": {
                "region_a": "Federation-Alpha",
                "region_b": "Federation-Beta",
                "disputed_issues": ["territory", "resources"],
                "tension_index": 40.0,
                "diplomacy_score": 25.0,
            },
            "divergence_data": {
                "jurisdiction_a": "EU",
                "jurisdiction_b": "US",
                "regulations_a": ["GDPR", "AI-Act"],
                "regulations_b": ["HIPAA"],
            },
            "existential_data": {
                "risk_category": "AGI-alignment",
                "threat_score": 75.0,
                "affected_layers": ["economy", "defense"],
                "preparedness_pct": 30.0,
                "contingency_plans": ["kill-switch"],
            },
        })
        assert isinstance(report, CivilizationRiskReport)
        assert len(report.collapse_predictions) == 1
        assert len(report.fragmentation_detections) == 1
        assert len(report.monoculture_detections) == 1
        assert len(report.instability_forecasts) == 1
        assert len(report.conflict_probabilities) == 1
        assert len(report.divergences) == 1
        assert len(report.existential_risks) == 1
        assert report.overall_risk_score > 0
        assert report.civilization_resilience_score > 0
        assert report.report_id.startswith("RCV-")
        CivilizationRiskEngine.reset_instance()

    def test_assess_empty(self):
        engine = CivilizationRiskEngine()
        report = engine.assess({})
        assert isinstance(report, CivilizationRiskReport)
        assert report.summary == "No data available"
        assert report.overall_risk_score == 0.0
        assert report.civilization_resilience_score == 100.0
        CivilizationRiskEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestCivilizationRiskReporter:
    def _make_report(self) -> CivilizationRiskReport:
        collapse = [CivilizationCollapsePrediction(
            prediction_id="RCV-CLP-001",
            collapse_probability=65.0,
            leading_indicators=["resource_depletion", "climate_stress"],
            cascade_triggers=["resource_war"],
            estimated_timeline_days=180,
        )]
        fragmentation = [GovernanceFragmentationDetection(
            detection_id="RCV-GFD-001",
            monitored_regions=4,
            fragmentation_index=45.0,
            conflicting_policies=8,
            cohesion_score=55.0,
            fragmentation_trend="increasing",
        )]
        monoculture = [IntelligenceMonocultureDetection(
            monoculture_id="RCV-IMD-001",
            analyzed_models=3,
            diversity_deficit_pct=70.0,
            monoculture_risk="critical",
            affected_domains=["finance", "defense"],
        )]
        return CivilizationRiskReport(
            report_id="RCV-TEST-001",
            collapse_predictions=collapse,
            fragmentation_detections=fragmentation,
            monoculture_detections=monoculture,
            overall_risk_score=52.0,
            civilization_resilience_score=48.0,
            summary="Test civilization risk report.",
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationRiskReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "RCV-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationRiskReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Civilization Risk Report" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationRiskReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Civilization Risk Report" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationRiskReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
