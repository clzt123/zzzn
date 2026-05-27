"""tests/unit/test_command_center.py — tests for executive command center"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from executive.command_center.schemas import (
    LivePlatformPosture,
    ActiveIncident,
    ReliabilityHeatmap,
    FactoryOperationalRanking,
    AIGovernanceHealth,
    ScalingPressure,
    CostEfficiencyTrend,
    RecoveryReadinessScore,
    CommandCenterReport,
)
from executive.command_center.posture import PostureAggregator
from executive.command_center.heatmap import HeatmapGenerator
from executive.command_center.scaling_pressure import ScalingPressureCalculator
from executive.command_center.recovery_readiness import RecoveryReadinessCalculator
from executive.command_center.engine import CommandCenterEngine
from executive.command_center.reporter import CommandCenterReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestCommandCenterSchemas:
    def test_posture_defaults(self):
        p = LivePlatformPosture(posture_id="P1")
        assert p.overall_status == "unknown"

    def test_active_incident_defaults(self):
        inc = ActiveIncident(incident_id="I1")
        assert inc.severity == "sev3"

    def test_factory_ranking_defaults(self):
        fr = FactoryOperationalRanking(ranking_id="R1", factory_id="F1")
        assert fr.status == "fair"

    def test_report_version(self):
        report = CommandCenterReport(report_id="CC-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Posture
# ---------------------------------------------------------------------------

class TestPostureAggregator:
    def test_healthy(self):
        agg = PostureAggregator()
        posture = agg.assess(services_healthy=5)
        assert posture.overall_status == "healthy"

    def test_degraded(self):
        agg = PostureAggregator()
        posture = agg.assess(active_incidents=1, services_healthy=3)
        assert posture.overall_status == "degraded"

    def test_critical(self):
        agg = PostureAggregator()
        posture = agg.assess(services_down=1)
        assert posture.overall_status == "critical"


# ---------------------------------------------------------------------------
# Heatmap
# ---------------------------------------------------------------------------

class TestHeatmapGenerator:
    def test_generate(self):
        gen = HeatmapGenerator()
        heatmap = gen.generate(services={"api": 95.0, "sse": 82.0})
        assert heatmap.services["api"] == 95.0

    def test_average_score(self):
        gen = HeatmapGenerator()
        heatmap = gen.generate(services={"api": 90.0, "sse": 80.0})
        assert gen.average_score(heatmap) == 85.0

    def test_lowest_service(self):
        gen = HeatmapGenerator()
        heatmap = gen.generate(services={"api": 90.0, "sse": 70.0, "worker": 85.0})
        assert gen.lowest_service(heatmap) == "sse"


# ---------------------------------------------------------------------------
# Scaling Pressure
# ---------------------------------------------------------------------------

class TestScalingPressureCalculator:
    def test_high_pressure(self):
        calc = ScalingPressureCalculator()
        result = calc.calculate("api", current_load_pct=90.0, trend_factor=1.2)
        assert "Scale up immediately" in result.recommendation

    def test_low_pressure(self):
        calc = ScalingPressureCalculator()
        result = calc.calculate("api", current_load_pct=20.0, trend_factor=0.9)
        assert result.recommendation == "No action needed"


# ---------------------------------------------------------------------------
# Recovery Readiness
# ---------------------------------------------------------------------------

class TestRecoveryReadinessCalculator:
    def test_high_readiness(self):
        calc = RecoveryReadinessCalculator()
        result = calc.calculate(backup_health=100.0, rollback_readiness=100.0, failover_tested=True)
        assert result.grade == "A"

    def test_low_readiness(self):
        calc = RecoveryReadinessCalculator()
        result = calc.calculate(backup_health=10.0, rollback_readiness=10.0)
        assert result.grade in ("D", "F")

    def test_failover_boost(self):
        calc = RecoveryReadinessCalculator()
        with_failover = calc.calculate(backup_health=60.0, rollback_readiness=60.0, failover_tested=True)
        without_failover = calc.calculate(backup_health=60.0, rollback_readiness=60.0, failover_tested=False)
        assert with_failover.overall_score > without_failover.overall_score


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestCommandCenterEngine:
    def test_singleton(self):
        e1 = CommandCenterEngine.get_instance()
        e2 = CommandCenterEngine.get_instance()
        assert e1 is e2
        CommandCenterEngine.reset_instance()

    def test_render_empty(self):
        engine = CommandCenterEngine()
        report = engine.render()
        assert isinstance(report, CommandCenterReport)
        assert report.posture is not None
        CommandCenterEngine.reset_instance()

    def test_render_with_data(self):
        engine = CommandCenterEngine()
        report = engine.render(data={
            "active_incidents": 1,
            "services_healthy": 4,
            "services_degraded": 1,
            "incidents": [{"id": "INC-1", "title": "Test", "severity": "sev2"}],
            "reliability_scores": {"api": 95.0, "sse": 80.0},
            "factories": [{"id": "alpha", "score": 92.0}, {"id": "beta", "score": 65.0}],
            "scaling_services": [{"name": "api", "load_pct": 85.0, "trend_factor": 1.1}],
            "failover_tested": True,
        })
        assert len(report.active_incidents) == 1
        assert len(report.factory_rankings) == 2
        CommandCenterEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestCommandCenterReporter:
    def test_export_json(self):
        report = CommandCenterReport(report_id="CC-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CommandCenterReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)

    def test_export_markdown(self):
        report = CommandCenterReport(report_id="CC-TEST-002", summary="All clear.")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CommandCenterReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)

    def test_export_html(self):
        report = CommandCenterReport(report_id="CC-TEST-003")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CommandCenterReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                assert "Command Center" in f.read()

    def test_export_grafana_json(self):
        report = CommandCenterReport(report_id="CC-TEST-004")
        posture = LivePlatformPosture(posture_id="P1", overall_status="healthy")
        report.posture = posture
        readiness = RecoveryReadinessScore(readiness_id="R1", overall_score=85.0)
        report.recovery_readiness = readiness
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CommandCenterReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
