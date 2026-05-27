"""tests/unit/test_executive.py — tests for executive intelligence layer"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from executive.schemas import (
    AIGovernancePosture,
    CostEfficiencyTrend,
    ExecutiveReport,
    FactoryRanking,
    PlatformRiskSummary,
    ReliabilityTrend,
    WeeklyExecutiveSummary,
)
from executive.weekly_summary import WeeklySummaryGenerator
from executive.risk_panel import RiskPanelGenerator
from executive.reliability_trend import ReliabilityTrendGenerator
from executive.cost_efficiency import CostEfficiencyAnalyzer
from executive.governance_posture import GovernancePostureScorer
from executive.factory_ranking import FactoryRankingGenerator
from executive.engine import ExecutiveReportEngine
from executive.reporter import ExecutiveReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestExecutiveSchemas:
    def test_weekly_summary_defaults(self):
        ws = WeeklyExecutiveSummary(week_start="2026-05-25", week_end="2026-05-31")
        assert ws.overall_status == "healthy"
        assert ws.key_highlights == []

    def test_platform_risk_summary_defaults(self):
        rs = PlatformRiskSummary()
        assert rs.risk_level == "low"
        assert rs.trend == "stable"

    def test_reliability_trend_defaults(self):
        rt = ReliabilityTrend(metric_name="test")
        assert rt.trend == "stable"
        assert rt.current_value == 0.0

    def test_cost_efficiency_defaults(self):
        ce = CostEfficiencyTrend(period="test")
        assert ce.trend == "stable"
        assert ce.total_tokens == 0

    def test_governance_posture_defaults(self):
        gp = AIGovernancePosture()
        assert gp.overall_posture == 100.0
        assert gp.posture_level == "excellent"

    def test_factory_ranking_defaults(self):
        fr = FactoryRanking(factory_id="F1")
        assert fr.overall_score == 100.0
        assert fr.trend == "flat"

    def test_executive_report_version(self):
        report = ExecutiveReport(report_id="ER-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Weekly Summary
# ---------------------------------------------------------------------------

class TestWeeklySummaryGenerator:
    def test_generate_default(self):
        gen = WeeklySummaryGenerator()
        ws = gen.generate()
        assert ws.overall_status == "healthy"
        assert ws.week_start is not None

    def test_generate_with_risks(self):
        gen = WeeklySummaryGenerator()
        ws = gen.generate(
            risks=["risk-1", "risk-2", "risk-3"],
        )
        assert ws.overall_status == "critical"
        assert len(ws.key_risks) == 3

    def test_generate_with_warning(self):
        gen = WeeklySummaryGenerator()
        ws = gen.generate(risks=["risk-1"])
        assert ws.overall_status == "warning"

    def test_generate_explicit_week(self):
        gen = WeeklySummaryGenerator()
        ws = gen.generate(week_start="2026-05-25")
        assert ws.week_start == "2026-05-25"
        assert ws.week_end == "2026-05-31"


# ---------------------------------------------------------------------------
# Risk Panel
# ---------------------------------------------------------------------------

class TestRiskPanelGenerator:
    def test_empty_scores(self):
        gen = RiskPanelGenerator()
        rs = gen.generate()
        assert rs.risk_level == "low"
        assert rs.risk_score == 0.0

    def test_low_risk(self):
        gen = RiskPanelGenerator()
        rs = gen.generate(risk_scores=[10.0, 12.0])
        assert rs.risk_level == "low"

    def test_degrading_trend(self):
        gen = RiskPanelGenerator()
        rs = gen.generate(risk_scores=[10.0, 25.0])
        assert rs.trend == "degrading"
        assert rs.risk_score == 25.0


# ---------------------------------------------------------------------------
# Reliability Trend
# ---------------------------------------------------------------------------

class TestReliabilityTrendGenerator:
    def test_improving_trend(self):
        gen = ReliabilityTrendGenerator()
        rt = gen.generate(
            metric_name="latency",
            values=[100.0, 90.0, 80.0, 70.0],
        )
        assert rt.trend == "improving"

    def test_single_value(self):
        gen = ReliabilityTrendGenerator()
        rt = gen.generate(metric_name="latency", values=[50.0])
        assert rt.trend == "stable"
        assert rt.current_value == 50.0

    def test_change_pct(self):
        gen = ReliabilityTrendGenerator()
        rt = gen.generate(metric_name="latency", values=[100.0, 110.0])
        assert rt.change_pct == 10.0


# ---------------------------------------------------------------------------
# Cost Efficiency
# ---------------------------------------------------------------------------

class TestCostEfficiencyAnalyzer:
    def test_no_analyses(self):
        analyzer = CostEfficiencyAnalyzer()
        ce = analyzer.analyze(
            period="test",
            total_tokens=1000,
            total_cost_usd=5.0,
            successful_analyses=0,
        )
        assert ce.cost_per_successful_analysis == 0.0

    def test_with_analyses(self):
        analyzer = CostEfficiencyAnalyzer()
        ce = analyzer.analyze(
            period="test",
            total_tokens=5000,
            total_cost_usd=10.0,
            successful_analyses=100,
        )
        assert ce.cost_per_successful_analysis == 0.1

    def test_improving_efficiency(self):
        analyzer = CostEfficiencyAnalyzer()
        ce = analyzer.analyze(
            period="test",
            total_tokens=1000,
            total_cost_usd=2.0,
            successful_analyses=10,
            historical_cost_per_analysis=[0.5, 0.4, 0.3, 0.2],
        )
        assert ce.trend == "improving"


# ---------------------------------------------------------------------------
# Governance Posture
# ---------------------------------------------------------------------------

class TestGovernancePostureScorer:
    def test_perfect_score(self):
        scorer = GovernancePostureScorer()
        gp = scorer.score()
        assert gp.overall_posture == 100.0
        assert gp.posture_level == "excellent"

    def test_fair_score(self):
        scorer = GovernancePostureScorer()
        gp = scorer.score(
            schema_compliance=60.0,
            cross_layer_isolation=70.0,
            observability_coverage=65.0,
            rollback_readiness=50.0,
            prompt_versioning=55.0,
            payload_typing=60.0,
        )
        assert gp.posture_level == "fair"

    def test_poor_score(self):
        scorer = GovernancePostureScorer()
        gp = scorer.score(
            schema_compliance=40.0,
            cross_layer_isolation=30.0,
            observability_coverage=20.0,
            rollback_readiness=50.0,
            prompt_versioning=10.0,
            payload_typing=5.0,
        )
        assert gp.posture_level == "poor"


# ---------------------------------------------------------------------------
# Factory Ranking
# ---------------------------------------------------------------------------

class TestFactoryRankingGenerator:
    def test_empty(self):
        gen = FactoryRankingGenerator()
        rankings = gen.generate([])
        assert rankings == []

    def test_ranking_order(self):
        gen = FactoryRankingGenerator()
        rankings = gen.generate([
            {"factory_id": "F1", "overall_score": 80.0},
            {"factory_id": "F2", "overall_score": 95.0},
            {"factory_id": "F3", "overall_score": 70.0},
        ])
        assert rankings[0].factory_id == "F2"
        assert rankings[0].rank == 1
        assert rankings[2].factory_id == "F3"
        assert rankings[2].rank == 3

    def test_trend_arrows(self):
        gen = FactoryRankingGenerator()
        rankings = gen.generate([
            {"factory_id": "F1", "overall_score": 90.0, "previous_score": 80.0},
            {"factory_id": "F2", "overall_score": 70.0, "previous_score": 80.0},
            {"factory_id": "F3", "overall_score": 85.0, "previous_score": 85.0},
        ])
        # Sorted by score: F1(90) > F3(85) > F2(70)
        trends = {r.factory_id: r.trend for r in rankings}
        assert trends["F1"] == "up"
        assert trends["F2"] == "down"
        assert trends["F3"] == "flat"


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestExecutiveReportEngine:
    def test_singleton(self):
        e1 = ExecutiveReportEngine.get_instance()
        e2 = ExecutiveReportEngine.get_instance()
        assert e1 is e2
        ExecutiveReportEngine.reset_instance()

    def test_singleton_reset(self):
        e1 = ExecutiveReportEngine.get_instance()
        ExecutiveReportEngine.reset_instance()
        e2 = ExecutiveReportEngine.get_instance()
        assert e1 is not e2
        ExecutiveReportEngine.reset_instance()

    def test_run_default(self):
        engine = ExecutiveReportEngine()
        report = engine.run()
        assert isinstance(report, ExecutiveReport)
        assert report.report_id.startswith("EXEC-")
        assert report.weekly_summary is not None
        assert report.risk_summary is not None
        assert report.governance_posture is not None

    def test_run_with_data(self):
        engine = ExecutiveReportEngine()
        ws = WeeklySummaryGenerator().generate()
        report = engine.run(
            weekly_summary=ws,
            reliability_trends=[
                ReliabilityTrend(metric_name="latency", values=[10.0, 20.0]),
            ],
            factory_rankings=[
                {"factory_id": "F-A", "overall_score": 88.0},
                {"factory_id": "F-B", "overall_score": 92.0},
            ],
        )
        assert len(report.reliability_trends) == 1
        assert len(report.factory_rankings) == 2


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestExecutiveReporter:
    def test_export_json(self):
        report = ExecutiveReport(report_id="EXEC-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "EXEC-TEST-001"

    def test_export_markdown(self):
        report = ExecutiveReport(
            report_id="EXEC-TEST-002",
            summary="Platform is healthy.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "EXEC-TEST-002" in content
            assert "Platform is healthy" in content

    def test_export_html(self):
        report = ExecutiveReport(
            report_id="EXEC-TEST-003",
            summary="All systems operational.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "EXEC-TEST-003" in content
            assert "All systems operational" in content

    def test_export_with_weekly_summary(self):
        ws = WeeklySummaryGenerator().generate(
            week_start="2026-05-25",
            highlights=["Deployed Phase 3"],
            risks=["Vendor latency increased"],
        )
        report = ExecutiveReport(
            report_id="EXEC-TEST-004",
            weekly_summary=ws,
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "2026-05-25" in content
            assert "Deployed Phase 3" in content
