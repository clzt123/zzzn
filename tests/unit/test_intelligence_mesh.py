"""tests/unit/test_intelligence_mesh.py — tests for executive intelligence mesh"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from executive.intelligence_mesh.schemas import (
    EnterprisePostureMap,
    WorldwideOperationalIntelligence,
    CognitiveGovernancePosture,
    PredictiveEnterpriseRisk,
    StrategicOptimizationOpportunity,
    AutonomousReadinessIndex,
    FederationIntelligenceMap,
    ExecutiveIntelligenceReport,
)
from executive.intelligence_mesh.posture_analyzer import EnterprisePostureAnalyzer
from executive.intelligence_mesh.ops_intelligence import WorldwideOpsIntelligenceAnalyzer
from executive.intelligence_mesh.governance_posture import CognitiveGovernancePostureAnalyzer
from executive.intelligence_mesh.predictive_risk import PredictiveEnterpriseRiskAnalyzer
from executive.intelligence_mesh.strategic_optimization import StrategicOptimizationAnalyzer
from executive.intelligence_mesh.autonomous_readiness import AutonomousReadinessAnalyzer
from executive.intelligence_mesh.federation_intelligence import FederationIntelligenceAnalyzer
from executive.intelligence_mesh.engine import ExecutiveIntelligenceEngine
from executive.intelligence_mesh.reporter import ExecutiveIntelligenceReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestIntelligenceMeshSchemas:
    def test_posture_map_defaults(self):
        pm = EnterprisePostureMap(map_id="PM-001")
        assert pm.global_status == "unknown"
        assert pm.total_regions == 0

    def test_ops_intel_defaults(self):
        oi = WorldwideOperationalIntelligence(intelligence_id="OI-001")
        assert oi.total_active_services == 0

    def test_governance_defaults(self):
        gp = CognitiveGovernancePosture(posture_id="GP-001")
        assert gp.automated_enforcement_pct == 0.0

    def test_risk_defaults(self):
        pr = PredictiveEnterpriseRisk(risk_id="PR-001")
        assert pr.risk_momentum == "steady"

    def test_optimization_defaults(self):
        so = StrategicOptimizationOpportunity(opportunity_id="SO-001")
        assert so.estimated_savings == 0.0

    def test_readiness_defaults(self):
        ar = AutonomousReadinessIndex(index_id="AR-001")
        assert ar.overall_readiness_pct == 0.0

    def test_federation_defaults(self):
        fm = FederationIntelligenceMap(map_id="FM-001")
        assert fm.federation_health_score == 100.0

    def test_report_version(self):
        report = ExecutiveIntelligenceReport(report_id="EIM-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# EnterprisePostureAnalyzer
# ---------------------------------------------------------------------------

class TestEnterprisePostureAnalyzer:
    def test_analyze(self):
        analyzer = EnterprisePostureAnalyzer()
        result = analyzer.analyze({"region_statuses": {"us-east": "healthy", "eu-west": "degraded", "ap-south": "critical"}})
        assert result["global_status"] == "critical"
        assert result["total_regions"] == 3

    def test_to_schema(self):
        analyzer = EnterprisePostureAnalyzer()
        result = analyzer.analyze({"region_statuses": {"us-east": "healthy"}})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, EnterprisePostureMap)
        assert schema.global_status == "healthy"


# ---------------------------------------------------------------------------
# WorldwideOpsIntelligenceAnalyzer
# ---------------------------------------------------------------------------

class TestWorldwideOpsIntelligenceAnalyzer:
    def test_analyze(self):
        analyzer = WorldwideOpsIntelligenceAnalyzer()
        result = analyzer.analyze({"total_active_services": 150, "failover_readiness_pct": 95.0})
        assert result["total_active_services"] == 150

    def test_to_schema(self):
        analyzer = WorldwideOpsIntelligenceAnalyzer()
        result = analyzer.analyze({"total_active_services": 100})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, WorldwideOperationalIntelligence)


# ---------------------------------------------------------------------------
# CognitiveGovernancePostureAnalyzer
# ---------------------------------------------------------------------------

class TestCognitiveGovernancePostureAnalyzer:
    def test_analyze(self):
        analyzer = CognitiveGovernancePostureAnalyzer()
        result = analyzer.analyze({"total_policies": 50, "automated_enforcement_pct": 80.0, "policy_conflicts_active": 3})
        assert result["total_policies"] == 50

    def test_to_schema(self):
        analyzer = CognitiveGovernancePostureAnalyzer()
        result = analyzer.analyze({"total_policies": 10})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, CognitiveGovernancePosture)


# ---------------------------------------------------------------------------
# PredictiveEnterpriseRiskAnalyzer
# ---------------------------------------------------------------------------

class TestPredictiveEnterpriseRiskAnalyzer:
    def test_analyze(self):
        analyzer = PredictiveEnterpriseRiskAnalyzer()
        result = analyzer.analyze({"enterprise_risk_score": 45.0, "risk_categories": {"cascading": 60}, "risk_momentum": "accelerating"})
        assert result["top_risk_category"] == "cascading"

    def test_to_schema(self):
        analyzer = PredictiveEnterpriseRiskAnalyzer()
        result = analyzer.analyze({"enterprise_risk_score": 30.0, "risk_categories": {}})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, PredictiveEnterpriseRisk)


# ---------------------------------------------------------------------------
# StrategicOptimizationAnalyzer
# ---------------------------------------------------------------------------

class TestStrategicOptimizationAnalyzer:
    def test_analyze(self):
        analyzer = StrategicOptimizationAnalyzer()
        results = analyzer.analyze({"opportunities": [
            {"area": "cloud-cost", "estimated_savings": 50000, "implementation_complexity": "medium", "investment": 20000},
        ]})
        assert len(results) == 1
        assert results[0]["opportunity_area"] == "cloud-cost"
        assert results[0]["expected_roi_pct"] > 0

    def test_to_schema(self):
        analyzer = StrategicOptimizationAnalyzer()
        schema = analyzer.to_schema({"opportunity_area": "test", "estimated_savings": 1000, "implementation_complexity": "low", "expected_roi_pct": 50.0})
        assert isinstance(schema, StrategicOptimizationOpportunity)


# ---------------------------------------------------------------------------
# AutonomousReadinessAnalyzer
# ---------------------------------------------------------------------------

class TestAutonomousReadinessAnalyzer:
    def test_analyze(self):
        analyzer = AutonomousReadinessAnalyzer()
        result = analyzer.analyze({"automation_coverage_pct": 75.0, "self_healing_coverage_pct": 60.0, "human_in_the_loop_gates": 3})
        assert result["overall_readiness_pct"] > 0

    def test_to_schema(self):
        analyzer = AutonomousReadinessAnalyzer()
        result = analyzer.analyze({"automation_coverage_pct": 50.0, "self_healing_coverage_pct": 40.0, "human_in_the_loop_gates": 5})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, AutonomousReadinessIndex)


# ---------------------------------------------------------------------------
# FederationIntelligenceAnalyzer
# ---------------------------------------------------------------------------

class TestFederationIntelligenceAnalyzer:
    def test_analyze(self):
        analyzer = FederationIntelligenceAnalyzer()
        result = analyzer.analyze({"federated_regions": 5, "cross_federation_latency_ms": 50.0, "data_sovereignty_compliance_pct": 95.0})
        assert result["federation_health_score"] > 0

    def test_to_schema(self):
        analyzer = FederationIntelligenceAnalyzer()
        result = analyzer.analyze({"federated_regions": 3, "data_sovereignty_compliance_pct": 100.0})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, FederationIntelligenceMap)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestExecutiveIntelligenceEngine:
    def test_singleton(self):
        e1 = ExecutiveIntelligenceEngine.get_instance()
        e2 = ExecutiveIntelligenceEngine.get_instance()
        assert e1 is e2
        ExecutiveIntelligenceEngine.reset_instance()

    def test_assess(self):
        engine = ExecutiveIntelligenceEngine()
        report = engine.assess(data={
            "posture_data": {"region_statuses": {"us-east": "healthy", "eu-west": "degraded"}},
            "ops_data": {"total_active_services": 150, "failover_readiness_pct": 95.0},
            "governance_data": {"total_policies": 50, "automated_enforcement_pct": 80.0},
            "predictive_data": {"enterprise_risk_score": 30.0, "risk_categories": {"cascading": 45}},
            "optimization_data": {"opportunities": [{"area": "cloud-cost", "estimated_savings": 30000, "investment": 10000}]},
            "readiness_data": {"automation_coverage_pct": 70.0, "self_healing_coverage_pct": 55.0, "human_in_the_loop_gates": 2},
            "federation_data": {"federated_regions": 4, "data_sovereignty_compliance_pct": 98.0},
        })
        assert isinstance(report, ExecutiveIntelligenceReport)
        assert report.posture_map is not None
        assert report.operational_intelligence is not None
        assert report.governance_posture is not None
        assert report.predictive_risk is not None
        assert len(report.optimization_opportunities) == 1
        assert report.autonomous_readiness is not None
        assert report.federation_map is not None
        ExecutiveIntelligenceEngine.reset_instance()

    def test_assess_empty(self):
        engine = ExecutiveIntelligenceEngine()
        report = engine.assess({})
        assert isinstance(report, ExecutiveIntelligenceReport)
        assert report.summary == "No data available"
        ExecutiveIntelligenceEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestExecutiveIntelligenceReporter:
    def _make_report(self) -> ExecutiveIntelligenceReport:
        posture = EnterprisePostureMap(map_id="PM-001", global_status="healthy", total_regions=3, posture_trend="improving")
        readiness = AutonomousReadinessIndex(index_id="AR-001", overall_readiness_pct=75.0)
        return ExecutiveIntelligenceReport(
            report_id="EIM-TEST-001",
            posture_map=posture,
            autonomous_readiness=readiness,
            summary="Test intelligence report.",
            overall_intelligence_score=80.0,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveIntelligenceReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "EIM-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveIntelligenceReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Executive Intelligence Report" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveIntelligenceReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ExecutiveIntelligenceReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
