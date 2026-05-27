"""tests/unit/test_global_executive.py — tests for executive global command layer"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from executive.worldwide.schemas import (
    GlobalOperationsPosture,
    RegionHealthRanking,
    FederationStabilityMap,
    GlobalAIGovernancePosture,
    RegionalCostEfficiency,
    WorldwideIncidentMap,
    CascadingRiskForecast,
    GlobalExecutiveReport,
)
from executive.worldwide.posture import GlobalPostureAggregator
from executive.worldwide.region_ranking import RegionHealthRanker
from executive.worldwide.stability_map import FederationStabilityMapper
from executive.worldwide.ai_governance import GlobalAIGovernancePostureAnalyzer
from executive.worldwide.cost_efficiency import RegionalCostEfficiencyAnalyzer
from executive.worldwide.incident_map import WorldwideIncidentMapper
from executive.worldwide.risk_forecast import CascadingRiskForecaster
from executive.worldwide.engine import GlobalExecutiveEngine
from executive.worldwide.reporter import GlobalExecutiveReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestGlobalExecutiveSchemas:
    def test_posture_defaults(self):
        p = GlobalOperationsPosture(posture_id="GP-001")
        assert p.overall_status == "unknown"
        assert p.regions_healthy == 0
        assert p.regions_critical == 0

    def test_region_ranking_defaults(self):
        rr = RegionHealthRanking(ranking_id="R1", region_id="us-east")
        assert rr.status == "fair"
        assert rr.trend == "flat"
        assert rr.health_score == 0.0
        assert rr.incident_count == 0

    def test_report_version(self):
        report = GlobalExecutiveReport(report_id="GE-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Posture
# ---------------------------------------------------------------------------

class TestGlobalPostureAggregator:
    def test_aggregate_mixed_regions(self):
        agg = GlobalPostureAggregator()
        posture = agg.assess({
            "us-east": "healthy",
            "us-west": "degraded",
            "eu-central": "critical",
            "ap-south": "healthy",
        })
        assert posture.overall_status == "critical"
        assert posture.regions_healthy == 2
        assert posture.regions_degraded == 1
        assert posture.regions_critical == 1
        assert posture.total_regions == 4


# ---------------------------------------------------------------------------
# Region Ranking
# ---------------------------------------------------------------------------

class TestRegionHealthRanker:
    def test_rank(self):
        ranker = RegionHealthRanker()
        rankings = ranker.rank(
            region_scores={"us-east": 95.0, "eu-west": 65.0, "ap-south": 82.0},
            uptimes={"us-east": 99.9, "eu-west": 95.0, "ap-south": 98.5},
            incidents={"us-east": 0, "eu-west": 3, "ap-south": 0},
        )
        assert len(rankings) == 3
        assert rankings[0].region_id == "us-east"
        assert rankings[0].rank == 1
        assert rankings[0].status == "excellent"
        assert rankings[-1].region_id == "eu-west"
        assert rankings[-1].status == "fair"

    def test_top(self):
        ranker = RegionHealthRanker()
        ranker.rank(region_scores={"a": 90.0, "b": 70.0, "c": 85.0, "d": 60.0})
        top2 = ranker.top(2)
        assert len(top2) == 2
        assert top2[0].region_id == "a"
        assert top2[1].region_id == "c"


# ---------------------------------------------------------------------------
# Stability Map
# ---------------------------------------------------------------------------

class TestFederationStabilityMapper:
    def test_map_stability(self):
        mapper = FederationStabilityMapper()
        sm = mapper.map_stability(
            region_stabilities={"us-east": 95.0, "eu-west": 55.0, "ap-south": 80.0},
            dependencies={"us-east": ["eu-west", "ap-south"], "eu-west": ["ap-south"]},
        )
        assert sm.stability_score == pytest.approx(76.67, abs=0.01)
        assert "eu-west" in sm.unstable_regions
        assert len(sm.critical_paths) > 0


# ---------------------------------------------------------------------------
# AI Governance
# ---------------------------------------------------------------------------

class TestGlobalAIGovernancePostureAnalyzer:
    def test_analyze(self):
        analyzer = GlobalAIGovernancePostureAnalyzer()
        posture = analyzer.analyze(
            region_compliance={"us-east": 98.0, "eu-west": 72.0, "ap-south": 90.0},
            violations=1,
            drifts=2,
        )
        assert posture.regions_compliant == 2
        assert posture.regions_non_compliant == 1
        assert posture.critical_violations == 1
        assert posture.policy_drifts_detected == 2
        assert posture.overall_compliance_pct > 0


# ---------------------------------------------------------------------------
# Cost Efficiency
# ---------------------------------------------------------------------------

class TestRegionalCostEfficiencyAnalyzer:
    def test_analyze_and_compare(self):
        analyzer = RegionalCostEfficiencyAnalyzer()
        a1 = analyzer.analyze("us-east", monthly_cost=5000.0, request_count=100000, waste_pct=5.0)
        a2 = analyzer.analyze("eu-west", monthly_cost=12000.0, request_count=50000, waste_pct=30.0)

        assert a1.region_id == "us-east"
        assert a1.cost_per_request > 0
        assert a2.region_id == "eu-west"
        assert a2.efficiency_score < a1.efficiency_score

        comparison = analyzer.compare([a1, a2])
        assert comparison["best"] is a1
        assert comparison["worst"] is a2
        assert comparison["count"] == 2


# ---------------------------------------------------------------------------
# Incident Map
# ---------------------------------------------------------------------------

class TestWorldwideIncidentMapper:
    def test_map_incidents(self):
        mapper = WorldwideIncidentMapper()
        im = mapper.map_incidents(
            incidents_by_region={"us-east": 3, "eu-west": 1, "ap-south": 5},
            severity_breakdown={"critical": 1, "high": 2, "medium": 4},
        )
        assert im.total_active_incidents == 9
        assert im.hottest_region == "ap-south"
        assert im.global_severity == "critical"


# ---------------------------------------------------------------------------
# Risk Forecast
# ---------------------------------------------------------------------------

class TestCascadingRiskForecaster:
    def test_forecast(self):
        forecaster = CascadingRiskForecaster()
        forecast = forecaster.forecast(
            risk_sources=[
                {"region": "eu-west", "risk_level": 75.0, "type": "infrastructure"},
                {"region": "ap-south", "risk_level": 30.0, "type": "network"},
            ],
            dependencies={"eu-west": ["us-east", "ap-south"]},
        )
        assert forecast.risk_score > 0
        assert "eu-west" in forecast.high_risk_regions
        assert len(forecast.predicted_cascades) > 0
        assert forecast.probability_of_global_outage > 0
        assert len(forecast.recommended_preventions) > 0


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestGlobalExecutiveEngine:
    def test_singleton(self):
        e1 = GlobalExecutiveEngine.get_instance()
        e2 = GlobalExecutiveEngine.get_instance()
        assert e1 is e2
        GlobalExecutiveEngine.reset_instance()

    def test_assess_with_data(self):
        engine = GlobalExecutiveEngine()
        report = engine.assess(data={
            "region_health": {"us-east": "healthy", "eu-west": "degraded"},
            "region_scores": {"us-east": 95.0, "eu-west": 65.0},
            "uptimes": {"us-east": 99.9, "eu-west": 95.0},
            "region_incidents": {"us-east": 0, "eu-west": 2},
            "region_stabilities": {"us-east": 95.0, "eu-west": 55.0},
            "dependencies": {"eu-west": ["us-east"]},
            "region_compliance": {"us-east": 98.0, "eu-west": 80.0},
            "violations": 0,
            "drifts": 1,
            "cost_data": [
                {"region_id": "us-east", "monthly_cost": 3000.0, "request_count": 80000, "waste_pct": 5.0},
                {"region_id": "eu-west", "monthly_cost": 8000.0, "request_count": 40000, "waste_pct": 20.0},
            ],
            "incidents_by_region": {"us-east": 1, "eu-west": 3},
            "severity_breakdown": {"critical": 0, "high": 1, "medium": 2},
            "risk_sources": [
                {"region": "eu-west", "risk_level": 65.0, "type": "infrastructure"},
            ],
        })
        assert isinstance(report, GlobalExecutiveReport)
        assert report.posture is not None
        assert len(report.region_rankings) == 2
        assert report.stability_map is not None
        assert report.ai_governance is not None
        assert len(report.cost_efficiencies) == 2
        assert report.incident_map is not None
        assert report.risk_forecast is not None
        assert len(report.summary) > 0
        GlobalExecutiveEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestGlobalExecutiveReporter:
    def _make_report(self) -> GlobalExecutiveReport:
        posture = GlobalOperationsPosture(
            posture_id="GP-001", overall_status="healthy",
            regions_healthy=3, regions_degraded=0, regions_critical=0,
            total_regions=3,
        )
        rankings = [
            RegionHealthRanking(
                ranking_id="R1", region_id="us-east", rank=1,
                health_score=95.0, status="excellent", trend="up",
            ),
        ]
        stability = FederationStabilityMap(
            map_id="SM-001", stability_score=90.0,
            region_stabilities={"us-east": 95.0},
        )
        governance = GlobalAIGovernancePosture(
            posture_id="GOV-001", overall_compliance_pct=95.0,
        )
        incident_map = WorldwideIncidentMap(
            map_id="IM-001", total_active_incidents=1,
            incidents_by_region={"us-east": 1},
            global_severity="low",
        )
        risk_forecast = CascadingRiskForecast(
            forecast_id="RF-001", risk_score=10.0,
        )
        return GlobalExecutiveReport(
            report_id="GE-TEST-001",
            posture=posture,
            region_rankings=rankings,
            stability_map=stability,
            ai_governance=governance,
            incident_map=incident_map,
            risk_forecast=risk_forecast,
            summary="Test report summary.",
            overall_grade="A",
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "GE-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Global Executive Report" in content
            assert "us-east" in content
            assert "Summary" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Global Executive Report" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GlobalExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
