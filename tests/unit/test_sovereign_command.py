"""tests/unit/test_sovereign_command.py — tests for worldwide sovereign command center"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from executive.sovereign_command.schemas import (
    SovereignOperationalPosture,
    GlobalGovernanceHeatmap,
    AISovereigntyScore,
    WorldwideCognitiveStability,
    EnterpriseNeuralIntelligenceMap,
    SystemicRiskForecast,
    InfrastructureResilienceIndex,
    AutonomousReadinessTrajectory,
    SovereignCommandReport,
)
from executive.sovereign_command.posture_analyzer import SovereignOperationalPostureAnalyzer
from executive.sovereign_command.governance_heatmap import GlobalGovernanceHeatmapAnalyzer
from executive.sovereign_command.sovereignty_scorer import AISovereigntyScorer
from executive.sovereign_command.cognitive_stability import WorldwideCognitiveStabilityAnalyzer
from executive.sovereign_command.neural_intel_map import EnterpriseNeuralIntelligenceMapper
from executive.sovereign_command.systemic_risk_forecaster import SystemicRiskForecaster
from executive.sovereign_command.infrastructure_resilience import InfrastructureResilienceAnalyzer
from executive.sovereign_command.readiness_trajectory import AutonomousReadinessTrajectoryProjector
from executive.sovereign_command.engine import SovereignCommandEngine
from executive.sovereign_command.reporter import SovereignCommandReporter


class TestSovereignCommandSchemas:
    def test_posture_defaults(self):
        p = SovereignOperationalPosture(posture_id="SOP-001")
        assert p.overall_status == "stable"

    def test_heatmap_defaults(self):
        h = GlobalGovernanceHeatmap(heatmap_id="GGH-001")
        assert h.heatmap_score == 100.0

    def test_sovereignty_defaults(self):
        s = AISovereigntyScore(score_id="AIS-001")
        assert s.overall_sovereignty_pct == 100.0

    def test_stability_defaults(self):
        s = WorldwideCognitiveStability(stability_id="WCS-001")
        assert s.stability_index == 100.0

    def test_neural_map_defaults(self):
        n = EnterpriseNeuralIntelligenceMap(map_id="ENI-001")
        assert n.neural_map_health == 100.0

    def test_risk_forecast_defaults(self):
        r = SystemicRiskForecast(forecast_id="SRF-001")
        assert r.forecast_horizon_days == 90

    def test_resilience_defaults(self):
        r = InfrastructureResilienceIndex(resilience_id="IRI-001")
        assert r.resilience_trajectory == "improving"

    def test_trajectory_defaults(self):
        t = AutonomousReadinessTrajectory(trajectory_id="ART-001")
        assert t.trajectory_confidence_pct == 95.0

    def test_report_version(self):
        report = SovereignCommandReport(report_id="ESC-TEST")
        assert report.__version__ == "1.0.0"


class TestSovereignOperationalPostureAnalyzer:
    def test_analyze_stable(self):
        analyzer = SovereignOperationalPostureAnalyzer()
        result = analyzer.analyze({"region_statuses": {"us-east": "healthy", "eu-west": "healthy"}})
        assert result["overall_status"] == "stable"

    def test_analyze_critical(self):
        analyzer = SovereignOperationalPostureAnalyzer()
        result = analyzer.analyze({"region_statuses": {"us-east": "critical", "eu-west": "degraded"}})
        assert result["overall_status"] == "critical"

    def test_to_schema(self):
        analyzer = SovereignOperationalPostureAnalyzer()
        result = analyzer.analyze({"region_statuses": {"us-east": "healthy"}})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, SovereignOperationalPosture)


class TestGlobalGovernanceHeatmapAnalyzer:
    def test_analyze(self):
        analyzer = GlobalGovernanceHeatmapAnalyzer()
        result = analyzer.analyze({
            "regions": [
                {"code": "us", "compliance": 90},
                {"code": "eu", "compliance": 60},
                {"code": "ap", "compliance": 25},
            ],
        })
        assert result["high_compliance_regions"] == 1
        assert result["low_compliance_regions"] == 1
        assert len(result["critical_hotspots"]) == 1

    def test_to_schema(self):
        analyzer = GlobalGovernanceHeatmapAnalyzer()
        result = analyzer.analyze({"regions": [{"code": "us", "compliance": 95}]})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, GlobalGovernanceHeatmap)


class TestAISovereigntyScorer:
    def test_score(self):
        scorer = AISovereigntyScorer()
        result = scorer.score({
            "data_sovereignty": 90.0,
            "model_sovereignty": 85.0,
            "inference_sovereignty": 95.0,
            "governance_sovereignty": 88.0,
        })
        assert 80 < result["overall_sovereignty_pct"] < 100

    def test_to_schema(self):
        scorer = AISovereigntyScorer()
        result = scorer.score({"data_sovereignty": 100.0})
        schema = scorer.to_schema(result)
        assert isinstance(schema, AISovereigntyScore)


class TestWorldwideCognitiveStabilityAnalyzer:
    def test_analyze(self):
        analyzer = WorldwideCognitiveStabilityAnalyzer()
        result = analyzer.analyze({
            "cognitive_load": 30.0,
            "neural_health": 90.0,
            "cross_domain_coherence": 85.0,
            "semantic_conflicts": 2,
        })
        assert result["stability_index"] > 0

    def test_to_schema(self):
        analyzer = WorldwideCognitiveStabilityAnalyzer()
        result = analyzer.analyze({})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, WorldwideCognitiveStability)


class TestEnterpriseNeuralIntelligenceMapper:
    def test_map(self):
        mapper = EnterpriseNeuralIntelligenceMapper()
        result = mapper.map({
            "domains": ["mes", "rca", "governance", "ops"],
            "synapses": 10,
            "intelligence_flow_rate": 50.0,
            "cross_domain_links": 6,
        })
        assert len(result["connected_domains"]) == 4

    def test_to_schema(self):
        mapper = EnterpriseNeuralIntelligenceMapper()
        result = mapper.map({"domains": ["mes"]})
        schema = mapper.to_schema(result)
        assert isinstance(schema, EnterpriseNeuralIntelligenceMap)


class TestSystemicRiskForecaster:
    def test_forecast(self):
        forecaster = SystemicRiskForecaster()
        result = forecaster.forecast({
            "risk_scores": {"operational": 30, "governance": 40, "infrastructure": 20},
            "affected_domains": ["ops", "gov"],
            "forecast_horizon_days": 60,
        })
        assert result["systemic_risk_index"] > 0

    def test_to_schema(self):
        forecaster = SystemicRiskForecaster()
        result = forecaster.forecast({"risk_scores": {"test": 50}})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, SystemicRiskForecast)


class TestInfrastructureResilienceAnalyzer:
    def test_analyze(self):
        analyzer = InfrastructureResilienceAnalyzer()
        result = analyzer.analyze({
            "redundancy_score": 90.0,
            "failover_readiness_pct": 85.0,
            "recovery_time_objective_minutes": 15.0,
        })
        assert result["overall_resilience_pct"] > 0

    def test_to_schema(self):
        analyzer = InfrastructureResilienceAnalyzer()
        result = analyzer.analyze({})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, InfrastructureResilienceIndex)


class TestAutonomousReadinessTrajectoryProjector:
    def test_project(self):
        projector = AutonomousReadinessTrajectoryProjector()
        result = projector.project({
            "current_readiness_pct": 50.0,
            "acceleration_factor": 5.0,
        })
        assert result["projected_readiness_30d"] > result["current_readiness_pct"]

    def test_to_schema(self):
        projector = AutonomousReadinessTrajectoryProjector()
        result = projector.project({"current_readiness_pct": 40.0})
        schema = projector.to_schema(result)
        assert isinstance(schema, AutonomousReadinessTrajectory)


class TestSovereignCommandEngine:
    def test_singleton(self):
        e1 = SovereignCommandEngine.get_instance()
        e2 = SovereignCommandEngine.get_instance()
        assert e1 is e2
        SovereignCommandEngine.reset_instance()

    def test_assess(self):
        engine = SovereignCommandEngine()
        report = engine.assess(data={
            "posture_data": {"region_statuses": {"us": "healthy", "eu": "degraded"}},
            "heatmap_data": {"regions": [{"code": "us", "compliance": 90}, {"code": "eu", "compliance": 70}]},
            "sovereignty_data": {"data_sovereignty": 95.0},
            "stability_data": {"cognitive_load": 20.0, "neural_health": 90.0},
            "neural_data": {"domains": ["mes", "rca"], "synapses": 5},
            "risk_data": {"risk_scores": {"op": 30}},
            "resilience_data": {"redundancy_score": 88.0},
            "trajectory_data": {"current_readiness_pct": 60.0, "acceleration_factor": 3.0},
        })
        assert isinstance(report, SovereignCommandReport)
        assert report.operational_posture is not None
        assert report.governance_heatmap is not None
        assert report.ai_sovereignty_score is not None
        assert report.cognitive_stability is not None
        assert report.neural_intelligence_map is not None
        assert report.systemic_risk_forecast is not None
        assert report.infrastructure_resilience is not None
        assert report.autonomous_readiness_trajectory is not None
        SovereignCommandEngine.reset_instance()

    def test_assess_empty(self):
        engine = SovereignCommandEngine()
        report = engine.assess({})
        assert isinstance(report, SovereignCommandReport)
        assert report.summary == "No sovereign data available"
        SovereignCommandEngine.reset_instance()


class TestSovereignCommandReporter:
    def _make_report(self) -> SovereignCommandReport:
        posture = SovereignOperationalPosture(posture_id="ESC-001", overall_status="stable", regions_monitored=3)
        return SovereignCommandReport(
            report_id="ESC-TEST-001",
            operational_posture=posture,
            summary="Test sovereign command report.",
            overall_sovereign_score=92.0,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignCommandReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "ESC-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignCommandReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Worldwide Sovereign Command Report" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignCommandReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignCommandReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
