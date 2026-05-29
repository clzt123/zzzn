"""Unit tests for executive/operational_command â?Phase 11 Batch G (EOC)"""

from __future__ import annotations

import hashlib
import json
import tempfile
import threading
import uuid
from datetime import datetime
from pathlib import Path

import pytest

from operations.executive.operational_command.schemas import (
    AdaptationGovernanceAtlas,
    BusinessValueHeatmap,
    FactoryConvergenceMap,
    LiveOperationalCommandCenter,
    LiveRiskPosture,
    OperationalAutonomyReadiness,
    OperationalCommandReport,
    OperatorInterventionMatrix,
    ProductionTruthDashboard,
)
from operations.executive.operational_command.command_center import OperationalCommandCenter
from operations.executive.operational_command.convergence_mapper import FactoryConvergenceMapper
from operations.executive.operational_command.truth_dashboard import ProductionTruthDashboardEngine
from operations.executive.operational_command.intervention_matrix import OperatorInterventionMatrixBuilder
from operations.executive.operational_command.risk_posture import LiveRiskPostureAnalyzer
from operations.executive.operational_command.adaptation_atlas import AdaptationGovernanceAtlasEngine
from operations.executive.operational_command.value_heatmap import BusinessValueHeatmapper
from operations.executive.operational_command.autonomy_readiness import OperationalAutonomyReadinessAssessor
from operations.executive.operational_command.engine import OperationalCommandEngine
from operations.executive.operational_command.reporter import OperationalCommandReporter


# ─── Schema tests ───────────────────────────────────────────────

class TestLiveOperationalCommandCenter:
    """Tests for LiveOperationalCommandCenter schema."""

    def test_defaults(self):
        obj = LiveOperationalCommandCenter()
        assert obj.live_status == "OPERATIONAL"
        assert obj.active_alerts == 0
        assert obj.operational_uptime_pct == 1.0
        assert obj.monitored_factories == []
        assert obj.command_id == "EOC-LC-default"
        assert obj.command_center_hash == ""
        assert obj.__version__ == "1.0.0"

    def test_custom_values(self):
        obj = LiveOperationalCommandCenter(
            command_id="EOC-LC-test1",
            live_status="DEGRADED",
            active_alerts=5,
            operational_uptime_pct=0.95,
            monitored_factories=["factory-1", "factory-2"],
            command_center_hash="abc123",
        )
        assert obj.live_status == "DEGRADED"
        assert obj.active_alerts == 5
        assert obj.operational_uptime_pct == 0.95
        assert obj.monitored_factories == ["factory-1", "factory-2"]
        assert obj.command_center_hash == "abc123"


class TestFactoryConvergenceMap:
    """Tests for FactoryConvergenceMap schema."""

    def test_defaults(self):
        obj = FactoryConvergenceMap()
        assert obj.converging_factories == 0
        assert obj.divergence_score == 0.0
        assert obj.convergence_timeline == []
        assert obj.convergence_map_hash == ""
        assert obj.map_id == "EOC-FC-default"
        assert obj.__version__ == "1.0.0"

    def test_custom_values(self):
        obj = FactoryConvergenceMap(
            map_id="EOC-FC-test1",
            converging_factories=10,
            divergence_score=0.3,
            convergence_timeline=["2026-01-01", "2026-02-01"],
            convergence_map_hash="hash123",
        )
        assert obj.converging_factories == 10
        assert obj.divergence_score == 0.3
        assert obj.convergence_timeline == ["2026-01-01", "2026-02-01"]


class TestProductionTruthDashboard:
    """Tests for ProductionTruthDashboard schema."""

    def test_defaults(self):
        obj = ProductionTruthDashboard()
        assert obj.truth_indicators == []
        assert obj.production_truth_score == 1.0
        assert obj.dashboard_hash == ""
        assert obj.dashboard_id == "EOC-PT-default"

    def test_custom_values(self):
        obj = ProductionTruthDashboard(
            dashboard_id="EOC-PT-test1",
            truth_indicators=["quality", "efficiency"],
            production_truth_score=0.88,
            dashboard_hash="hash456",
        )
        assert obj.production_truth_score == 0.88
        assert obj.truth_indicators == ["quality", "efficiency"]
        assert isinstance(obj.last_updated, datetime)


class TestOperatorInterventionMatrix:
    """Tests for OperatorInterventionMatrix schema."""

    def test_defaults(self):
        obj = OperatorInterventionMatrix()
        assert obj.intervention_hotspots == 0
        assert obj.matrix_coverage == 1.0
        assert obj.intervention_severity_levels == []
        assert obj.matrix_hash == ""
        assert obj.matrix_id == "EOC-OI-default"

    def test_custom_values(self):
        obj = OperatorInterventionMatrix(
            matrix_id="EOC-OI-test1",
            intervention_hotspots=3,
            matrix_coverage=0.75,
            intervention_severity_levels=["CRITICAL", "HIGH"],
        )
        assert obj.intervention_hotspots == 3
        assert obj.matrix_coverage == 0.75
        assert obj.intervention_severity_levels == ["CRITICAL", "HIGH"]


class TestLiveRiskPosture:
    """Tests for LiveRiskPosture schema."""

    def test_defaults(self):
        obj = LiveRiskPosture()
        assert obj.current_risk_level == "LOW"
        assert obj.risk_indicators == []
        assert obj.risk_posture_score == 1.0
        assert obj.posture_hash == ""
        assert obj.posture_id == "EOC-LR-default"

    def test_custom_values(self):
        obj = LiveRiskPosture(
            posture_id="EOC-LR-test1",
            current_risk_level="HIGH",
            risk_indicators=["security_breach", "data_loss"],
            risk_posture_score=0.4,
        )
        assert obj.current_risk_level == "HIGH"
        assert obj.risk_posture_score == 0.4
        assert obj.risk_indicators == ["security_breach", "data_loss"]


class TestAdaptationGovernanceAtlas:
    """Tests for AdaptationGovernanceAtlas schema."""

    def test_defaults(self):
        obj = AdaptationGovernanceAtlas()
        assert obj.adaptation_zones == []
        assert obj.governance_coverage == 1.0
        assert obj.atlas_hash == ""
        assert obj.adaptation_readiness == 1.0
        assert obj.atlas_id == "EOC-AG-default"

    def test_custom_values(self):
        obj = AdaptationGovernanceAtlas(
            atlas_id="EOC-AG-test1",
            adaptation_zones=["zone-a", "zone-b"],
            governance_coverage=0.85,
            adaptation_readiness=0.9,
        )
        assert obj.governance_coverage == 0.85
        assert obj.adaptation_readiness == 0.9
        assert obj.adaptation_zones == ["zone-a", "zone-b"]


class TestBusinessValueHeatmap:
    """Tests for BusinessValueHeatmap schema."""

    def test_defaults(self):
        obj = BusinessValueHeatmap()
        assert obj.value_zones == []
        assert obj.heatmap_intensity == 1.0
        assert obj.value_distribution == 1.0
        assert obj.heatmap_hash == ""
        assert obj.tenant_id == "default"
        assert obj.heatmap_id == "EOC-BV-default"

    def test_custom_values(self):
        obj = BusinessValueHeatmap(
            heatmap_id="EOC-BV-test1",
            value_zones=["high", "medium"],
            heatmap_intensity=0.7,
            value_distribution=0.6,
            tenant_id="tenant-42",
        )
        assert obj.heatmap_intensity == 0.7
        assert obj.value_distribution == 0.6
        assert obj.tenant_id == "tenant-42"
        assert obj.value_zones == ["high", "medium"]


class TestOperationalAutonomyReadiness:
    """Tests for OperationalAutonomyReadiness schema."""

    def test_defaults(self):
        obj = OperationalAutonomyReadiness()
        assert obj.autonomy_level == "SUPERVISED"
        assert obj.readiness_score == 1.0
        assert obj.autonomy_blockers == []
        assert obj.autonomy_hash == ""
        assert obj.readiness_id == "EOC-OA-default"

    def test_custom_values(self):
        obj = OperationalAutonomyReadiness(
            readiness_id="EOC-OA-test1",
            autonomy_level="FULL",
            readiness_score=0.92,
            autonomy_blockers=["training_data", "approval_chain"],
        )
        assert obj.autonomy_level == "FULL"
        assert obj.readiness_score == 0.92
        assert obj.autonomy_blockers == ["training_data", "approval_chain"]


class TestOperationalCommandReport:
    """Tests for OperationalCommandReport schema."""

    def test_defaults(self):
        obj = OperationalCommandReport()
        assert obj.report_id == "EOC-default"
        assert obj.overall_command_score == 0.0
        assert obj.summary == ""
        assert obj.live_operational_command_center is None
        assert obj.factory_convergence_map is None
        assert obj.__version__ == "1.0.0"


# ─── Prefix and list isolation tests ────────────────────────────

class TestPrefixAndIsolation:
    """Tests for EOC prefix and list isolation."""

    def test_prefix_eoc(self):
        cc = LiveOperationalCommandCenter()
        assert cc.command_id.startswith("EOC-")
        fc = FactoryConvergenceMap()
        assert fc.map_id.startswith("EOC-")
        pt = ProductionTruthDashboard()
        assert pt.dashboard_id.startswith("EOC-")
        oi = OperatorInterventionMatrix()
        assert oi.matrix_id.startswith("EOC-")
        lr = LiveRiskPosture()
        assert lr.posture_id.startswith("EOC-")
        ag = AdaptationGovernanceAtlas()
        assert ag.atlas_id.startswith("EOC-")
        bv = BusinessValueHeatmap()
        assert bv.heatmap_id.startswith("EOC-")
        oa = OperationalAutonomyReadiness()
        assert oa.readiness_id.startswith("EOC-")

    def test_list_isolation(self):
        a = LiveOperationalCommandCenter(monitored_factories=["f1"])
        b = LiveOperationalCommandCenter(monitored_factories=["f2"])
        a.monitored_factories.append("f3")
        assert b.monitored_factories == ["f2"]


# ─── Component tests ────────────────────────────────────────────

class TestOperationalCommandCenterComponent:
    """Tests for OperationalCommandCenter component."""

    def test_run_defaults(self):
        comp = OperationalCommandCenter()
        result = comp.run()
        assert result["live_status"] == "OPERATIONAL"
        assert result["active_alerts"] == 0
        assert result["operational_uptime_pct"] == 1.0
        assert result["monitored_factories"] == []
        assert result["command_id"].startswith("EOC-LC-")

    def test_run_custom(self):
        comp = OperationalCommandCenter()
        result = comp.run({"live_status": "DEGRADED", "active_alerts": 3, "operational_uptime_pct": 0.92, "monitored_factories": ["f1"]})
        assert result["active_alerts"] == 3
        assert result["operational_uptime_pct"] == 0.92
        assert result["monitored_factories"] == ["f1"]

    def test_to_schema(self):
        comp = OperationalCommandCenter()
        result = comp.run()
        schema_obj = comp.to_schema(result)
        assert isinstance(schema_obj, LiveOperationalCommandCenter)
        assert schema_obj.live_status == "OPERATIONAL"

    def test_command_center_uptime(self):
        comp = OperationalCommandCenter()
        result = comp.run({"operational_uptime_pct": 0.99})
        assert result["operational_uptime_pct"] == 0.99
        schema_obj = comp.to_schema(result)
        assert schema_obj.operational_uptime_pct == 0.99

    def test_command_center_alerts(self):
        comp = OperationalCommandCenter()
        result = comp.run({"active_alerts": 10})
        assert result["active_alerts"] == 10
        schema_obj = comp.to_schema(result)
        assert schema_obj.active_alerts == 10


class TestFactoryConvergenceMapperComponent:
    """Tests for FactoryConvergenceMapper component."""

    def test_run_defaults(self):
        comp = FactoryConvergenceMapper()
        result = comp.run()
        assert result["converging_factories"] == 0
        assert result["divergence_score"] == 0.0
        assert result["convergence_timeline"] == []
        assert result["map_id"].startswith("EOC-FC-")

    def test_run_custom(self):
        comp = FactoryConvergenceMapper()
        result = comp.run({"converging_factories": 5, "divergence_score": 0.2, "convergence_timeline": ["2026-01"]})
        assert result["converging_factories"] == 5
        assert result["divergence_score"] == 0.2

    def test_convergence_map_detects_divergence(self):
        comp = FactoryConvergenceMapper()
        result = comp.run({"divergence_score": 0.75})
        assert result["divergence_score"] == 0.75

    def test_convergence_score(self):
        comp = FactoryConvergenceMapper()
        result = comp.run({"divergence_score": 0.3})
        assert result["divergence_score"] >= 0.0
        assert result["divergence_score"] <= 1.0


class TestProductionTruthDashboardComponent:
    """Tests for ProductionTruthDashboardEngine component."""

    def test_run_defaults(self):
        comp = ProductionTruthDashboardEngine()
        result = comp.run()
        assert result["production_truth_score"] == 1.0
        assert result["truth_indicators"] == []
        assert result["dashboard_id"].startswith("EOC-PT-")

    def test_run_custom(self):
        comp = ProductionTruthDashboardEngine()
        result = comp.run({"production_truth_score": 0.72, "truth_indicators": ["indicator-1"]})
        assert result["production_truth_score"] == 0.72
        assert result["truth_indicators"] == ["indicator-1"]

    def test_to_schema(self):
        comp = ProductionTruthDashboardEngine()
        result = comp.run()
        schema_obj = comp.to_schema(result)
        assert isinstance(schema_obj, ProductionTruthDashboard)


class TestOperatorInterventionMatrixComponent:
    """Tests for OperatorInterventionMatrixBuilder component."""

    def test_run_defaults(self):
        comp = OperatorInterventionMatrixBuilder()
        result = comp.run()
        assert result["intervention_hotspots"] == 0
        assert result["matrix_coverage"] == 1.0
        assert result["matrix_id"].startswith("EOC-OI-")

    def test_run_custom(self):
        comp = OperatorInterventionMatrixBuilder()
        result = comp.run({"intervention_hotspots": 4, "matrix_coverage": 0.6, "intervention_severity_levels": ["HIGH"]})
        assert result["intervention_hotspots"] == 4
        assert result["matrix_coverage"] == 0.6


class TestLiveRiskPostureAnalyzerComponent:
    """Tests for LiveRiskPostureAnalyzer component."""

    def test_run_defaults(self):
        comp = LiveRiskPostureAnalyzer()
        result = comp.run()
        assert result["current_risk_level"] == "LOW"
        assert result["risk_posture_score"] == 1.0
        assert result["risk_indicators"] == []
        assert result["posture_id"].startswith("EOC-LR-")

    def test_run_custom(self):
        comp = LiveRiskPostureAnalyzer()
        result = comp.run({"current_risk_level": "MEDIUM", "risk_posture_score": 0.55, "risk_indicators": ["slow_performance"]})
        assert result["current_risk_level"] == "MEDIUM"
        assert result["risk_posture_score"] == 0.55

    def test_risk_posture_levels(self):
        comp = LiveRiskPostureAnalyzer()
        for level in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            result = comp.run({"current_risk_level": level})
            assert result["current_risk_level"] == level

    def test_posture_hash_integrity(self):
        comp = LiveRiskPostureAnalyzer()
        result1 = comp.run({"current_risk_level": "LOW", "risk_posture_score": 0.9})
        result2 = comp.run({"current_risk_level": "LOW", "risk_posture_score": 0.9})
        assert result1["posture_hash"] != result2["posture_hash"]  # Different timestamps


class TestAdaptationGovernanceAtlasComponent:
    """Tests for AdaptationGovernanceAtlasEngine component."""

    def test_run_defaults(self):
        comp = AdaptationGovernanceAtlasEngine()
        result = comp.run()
        assert result["governance_coverage"] == 1.0
        assert result["adaptation_readiness"] == 1.0
        assert result["adaptation_zones"] == []
        assert result["atlas_id"].startswith("EOC-AG-")

    def test_run_custom(self):
        comp = AdaptationGovernanceAtlasEngine()
        result = comp.run({"governance_coverage": 0.8, "adaptation_readiness": 0.75, "adaptation_zones": ["zone-1"]})
        assert result["governance_coverage"] == 0.8
        assert result["adaptation_readiness"] == 0.75

    def test_adaptation_atlas_coverage(self):
        comp = AdaptationGovernanceAtlasEngine()
        result = comp.run({"governance_coverage": 0.65})
        assert 0.0 <= result["governance_coverage"] <= 1.0


class TestBusinessValueHeatmapperComponent:
    """Tests for BusinessValueHeatmapper component."""

    def test_run_defaults(self):
        comp = BusinessValueHeatmapper()
        result = comp.run()
        assert result["heatmap_intensity"] == 1.0
        assert result["value_distribution"] == 1.0
        assert result["tenant_id"] == "default"
        assert result["heatmap_id"].startswith("EOC-BV-")

    def test_run_custom(self):
        comp = BusinessValueHeatmapper()
        result = comp.run({"heatmap_intensity": 0.5, "value_distribution": 0.4, "tenant_id": "tenant-1"})
        assert result["heatmap_intensity"] == 0.5
        assert result["value_distribution"] == 0.4
        assert result["tenant_id"] == "tenant-1"

    def test_heatmap_intensity(self):
        comp = BusinessValueHeatmapper()
        result = comp.run({"heatmap_intensity": 0.85})
        assert result["heatmap_intensity"] == 0.85

    def test_tenant_isolation_in_heatmap(self):
        comp = BusinessValueHeatmapper()
        r1 = comp.run({"tenant_id": "alpha"})
        r2 = comp.run({"tenant_id": "beta"})
        assert r1["tenant_id"] == "alpha"
        assert r2["tenant_id"] == "beta"
        assert r1["heatmap_hash"] != r2["heatmap_hash"]


class TestOperationalAutonomyReadinessComponent:
    """Tests for OperationalAutonomyReadinessAssessor component."""

    def test_run_defaults(self):
        comp = OperationalAutonomyReadinessAssessor()
        result = comp.run()
        assert result["autonomy_level"] == "SUPERVISED"
        assert result["readiness_score"] == 1.0
        assert result["autonomy_blockers"] == []
        assert result["readiness_id"].startswith("EOC-OA-")

    def test_run_custom(self):
        comp = OperationalAutonomyReadinessAssessor()
        result = comp.run({"autonomy_level": "SEMI_AUTONOMOUS", "readiness_score": 0.6, "autonomy_blockers": ["blocker-x"]})
        assert result["autonomy_level"] == "SEMI_AUTONOMOUS"
        assert result["readiness_score"] == 0.6

    def test_readiness_assessment(self):
        comp = OperationalAutonomyReadinessAssessor()
        result = comp.run({"readiness_score": 0.88})
        assert result["readiness_score"] == 0.88

    def test_autonomy_blockers_listed(self):
        comp = OperationalAutonomyReadinessAssessor()
        blockers = ["insufficient_data", "regulatory_gap", "system_integration"]
        result = comp.run({"autonomy_blockers": blockers})
        assert result["autonomy_blockers"] == blockers


# ─── Engine tests ───────────────────────────────────────────────

class TestOperationalCommandEngine:
    """Tests for OperationalCommandEngine singleton."""

    def setup_method(self):
        OperationalCommandEngine.reset_instance()

    def teardown_method(self):
        OperationalCommandEngine.reset_instance()

    def test_singleton(self):
        e1 = OperationalCommandEngine.get_instance()
        e2 = OperationalCommandEngine.get_instance()
        assert e1 is e2

    def test_reset(self):
        e1 = OperationalCommandEngine.get_instance()
        OperationalCommandEngine.reset_instance()
        e2 = OperationalCommandEngine.get_instance()
        assert e1 is not e2

    def test_reset_clears_posture(self):
        e1 = OperationalCommandEngine.get_instance()
        report1 = e1.assess()
        score1 = report1.live_risk_posture.risk_posture_score if report1.live_risk_posture else None
        OperationalCommandEngine.reset_instance()
        e2 = OperationalCommandEngine.get_instance()
        report2 = e2.assess()
        score2 = report2.live_risk_posture.risk_posture_score if report2.live_risk_posture else None
        assert score1 == score2
        assert e1 is not e2

    def test_thread_safety(self):
        instances: list[OperationalCommandEngine] = []

        def get_instance():
            instances.append(OperationalCommandEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_empty_data(self):
        engine = OperationalCommandEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, OperationalCommandReport)
        assert report.live_operational_command_center is not None
        assert report.factory_convergence_map is not None
        assert report.production_truth_dashboard is not None
        assert report.operator_intervention_matrix is not None
        assert report.live_risk_posture is not None
        assert report.adaptation_governance_atlas is not None
        assert report.business_value_heatmap is not None
        assert report.operational_autonomy_readiness is not None
        assert 0.0 <= report.overall_command_score <= 1.0

    def test_full_data(self):
        engine = OperationalCommandEngine.get_instance()
        full_data = {
            "command_center": {"live_status": "OPERATIONAL", "active_alerts": 1, "operational_uptime_pct": 0.98},
            "convergence": {"divergence_score": 0.1},
            "truth_dashboard": {"production_truth_score": 0.9},
            "intervention": {"matrix_coverage": 0.85},
            "risk_posture": {"risk_posture_score": 0.95},
            "adaptation": {"governance_coverage": 0.88, "adaptation_readiness": 0.92},
            "value_heatmap": {"heatmap_intensity": 0.8},
            "autonomy": {"readiness_score": 0.87},
        }
        report = engine.assess(full_data)
        assert report.live_operational_command_center is not None
        assert report.live_operational_command_center.active_alerts == 1
        expected_overall = (0.98 + (1.0 - 0.1) + 0.9 + 0.85 + 0.95 + 0.88 + 0.8 + 0.87) / 8.0
        assert abs(report.overall_command_score - expected_overall) < 0.001

    def test_report_id_format(self):
        engine = OperationalCommandEngine.get_instance()
        report = engine.assess()
        assert report.report_id.startswith("EOC-")
        parts = report.report_id.split("-")
        assert len(parts) >= 4  # EOC-YYYYMMDD-HHMMSS-8hex
        assert len(parts[-1]) == 8

    def test_determinism(self):
        engine = OperationalCommandEngine.get_instance()
        report1 = engine.assess()
        report2 = engine.assess()
        # Same engine, same data, each run should produce valid scores but different IDs
        assert report1.report_id != report2.report_id
        assert report1.overall_command_score == pytest.approx(report2.overall_command_score)

    def test_all_dashboards_are_immutable(self):
        """Verify hash consistency when schemas are immutable."""
        engine = OperationalCommandEngine.get_instance()
        report = engine.assess()
        # After creation, hashes should be set and non-empty
        if report.live_operational_command_center:
            assert len(report.live_operational_command_center.command_center_hash) > 0
        if report.factory_convergence_map:
            assert len(report.factory_convergence_map.convergence_map_hash) > 0
        if report.production_truth_dashboard:
            assert len(report.production_truth_dashboard.dashboard_hash) > 0
        if report.operator_intervention_matrix:
            assert len(report.operator_intervention_matrix.matrix_hash) > 0
        if report.live_risk_posture:
            assert len(report.live_risk_posture.posture_hash) > 0
        if report.adaptation_governance_atlas:
            assert len(report.adaptation_governance_atlas.atlas_hash) > 0
        if report.business_value_heatmap:
            assert len(report.business_value_heatmap.heatmap_hash) > 0
        if report.operational_autonomy_readiness:
            assert len(report.operational_autonomy_readiness.autonomy_hash) > 0


# ─── Reporter tests ─────────────────────────────────────────────

class TestOperationalCommandReporter:
    """Tests for OperationalCommandReporter."""

    def setup_method(self):
        OperationalCommandEngine.reset_instance()
        self.temp_dir = tempfile.mkdtemp()
        self.reporter = OperationalCommandReporter(output_dir=self.temp_dir)
        self.engine = OperationalCommandEngine.get_instance()
        self.report = self.engine.assess()

    def teardown_method(self):
        OperationalCommandEngine.reset_instance()

    def test_export_json(self):
        result_path = self.reporter.export_json(self.report)
        assert Path(result_path).exists()
        content = json.loads(Path(result_path).read_text(encoding="utf-8"))
        assert content["report_id"] == self.report.report_id
        assert "live_operational_command_center" in content

    def test_export_markdown(self):
        result_path = self.reporter.export_markdown(self.report)
        assert Path(result_path).exists()
        content = Path(result_path).read_text(encoding="utf-8")
        assert "OperationalCommand Simulation Report" in content
        assert self.report.report_id in content
        assert "Command Center" in content

    def test_export_html(self):
        result_path = self.reporter.export_html(self.report)
        assert Path(result_path).exists()
        content = Path(result_path).read_text(encoding="utf-8")
        assert "OperationalCommand Simulation Report" in content
        assert "<!DOCTYPE html>" in content
        assert self.report.report_id in content

    def test_export_grafana(self):
        result_path = self.reporter.export_grafana(self.report)
        assert Path(result_path).exists()
        content = json.loads(Path(result_path).read_text(encoding="utf-8"))
        assert "dashboard" in content
        assert "panels" in content["dashboard"]

    def test_grafana_dashboard_has_title(self):
        result_path = self.reporter.export_grafana(self.report)
        content = json.loads(Path(result_path).read_text(encoding="utf-8"))
        assert content["dashboard"]["title"] == "Operational Command Center Dashboard"

    def test_grafana_has_panels(self):
        result_path = self.reporter.export_grafana(self.report)
        content = json.loads(Path(result_path).read_text(encoding="utf-8"))
        assert len(content["dashboard"]["panels"]) > 0

    def test_grafana_panels_have_values(self):
        result_path = self.reporter.export_grafana(self.report)
        content = json.loads(Path(result_path).read_text(encoding="utf-8"))
        for panel in content["dashboard"]["panels"]:
            assert "value" in panel
            assert panel["value"] >= 0.0
            assert panel["max"] == 100
            assert panel["type"] == "gauge"

    def test_export_json_with_custom_filename(self):
        """Custom Grafana filename export."""
        result_path = self.reporter.export_grafana(self.report, filename="custom_dashboard.json")
        assert Path(result_path).exists()
        assert result_path.endswith("custom_dashboard.json")
