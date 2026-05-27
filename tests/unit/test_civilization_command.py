"""Tests for the ECC (Executive Civilization Command) package.

Covers: 9 schema defaults, 8 components (analyze/built/map + to_schema),
engine (singleton + assess + empty data), reporter (json + md + html + grafana).
"""

from __future__ import annotations

import json
from datetime import datetime

import pytest

from executive.civilization_command.engine import CivilizationCommandEngine
from executive.civilization_command.entropy_heatmap import (
    EcosystemEntropyHeatmapBuilder,
)
from executive.civilization_command.evolution_readiness import (
    AutonomousEvolutionReadinessAnalyzer,
)
from executive.civilization_command.existential_dashboard import (
    ExistentialRiskDashboardBuilder,
)
from executive.civilization_command.intelligence_atlas import (
    SovereignIntelligenceAtlasBuilder,
)
from executive.civilization_command.posture_analyzer import CivilizationPostureAnalyzer
from executive.civilization_command.reporter import CivilizationCommandReporter
from executive.civilization_command.resilience_posture import (
    CivilizationResiliencePostureAnalyzer,
)
from executive.civilization_command.schemas import (
    AutonomousEvolutionReadiness,
    CivilizationCommandPosture,
    CivilizationCommandReport,
    CivilizationResiliencePosture,
    ConstitutionalStabilityMap,
    EcosystemEntropyHeatmap,
    ExistentialRiskDashboard,
    GovernanceTreatyMatrix,
    SovereignIntelligenceAtlas,
)
from executive.civilization_command.stability_mapper import ConstitutionalStabilityMapper
from executive.civilization_command.treaty_matrix import GovernanceTreatyMatrixAnalyzer


# ---------------------------------------------------------------------------
# Schema default-construction tests (9)
# ---------------------------------------------------------------------------

class TestCivilizationCommandPostureDefaults:
    """Verify defaults for CivilizationCommandPosture."""

    def test_default_construction(self) -> None:
        obj = CivilizationCommandPosture()
        assert obj.posture_id == "CCP-0001"
        assert obj.overall_status == "OPERATIONAL"
        assert obj.civilization_regions == 0
        assert obj.stable_regions == 0
        assert obj.degraded_regions == 0
        assert obj.critical_regions == 0
        assert obj.posture_trend == "STABLE"
        assert isinstance(obj.last_updated, datetime)


class TestSovereignIntelligenceAtlasDefaults:
    """Verify defaults for SovereignIntelligenceAtlas."""

    def test_default_construction(self) -> None:
        obj = SovereignIntelligenceAtlas()
        assert obj.atlas_id == "SIA-0001"
        assert obj.mapped_regions == 0
        assert obj.total_intelligence_nodes == 0
        assert obj.intelligence_density == 0.0
        assert obj.atlas_completeness_pct == 0.0
        assert obj.unmapped_zones == []
        assert isinstance(obj.generated_at, datetime)


class TestConstitutionalStabilityMapDefaults:
    """Verify defaults for ConstitutionalStabilityMap."""

    def test_default_construction(self) -> None:
        obj = ConstitutionalStabilityMap()
        assert obj.map_id == "CSM-0001"
        assert obj.tracked_constitutions == 0
        assert obj.stable_count == 0
        assert obj.drifting_count == 0
        assert obj.unstable_count == 0
        assert obj.stability_heatmap == {}
        assert obj.overall_stability_score == 0.0


class TestEcosystemEntropyHeatmapDefaults:
    """Verify defaults for EcosystemEntropyHeatmap."""

    def test_default_construction(self) -> None:
        obj = EcosystemEntropyHeatmap()
        assert obj.heatmap_id == "EEH-0001"
        assert obj.monitored_ecosystems == 0
        assert obj.entropy_levels == {}
        assert obj.high_entropy_zones == []
        assert obj.entropy_trend == "STABLE"
        assert obj.heatmap_score == 0.0


class TestGovernanceTreatyMatrixDefaults:
    """Verify defaults for GovernanceTreatyMatrix."""

    def test_default_construction(self) -> None:
        obj = GovernanceTreatyMatrix()
        assert obj.matrix_id == "GTM-0001"
        assert obj.total_treaties == 0
        assert obj.active_treaties == 0
        assert obj.treaty_violations == 0
        assert obj.treaty_compliance_pct == 0.0
        assert obj.pending_ratifications == 0


class TestExistentialRiskDashboardDefaults:
    """Verify defaults for ExistentialRiskDashboard."""

    def test_default_construction(self) -> None:
        obj = ExistentialRiskDashboard()
        assert obj.dashboard_id == "ERD-0001"
        assert obj.risk_categories == []
        assert obj.severity_distribution == {}
        assert obj.mitigated_risks == 0
        assert obj.unmitigated_risks == 0
        assert obj.dashboard_score == 0.0


class TestCivilizationResiliencePostureDefaults:
    """Verify defaults for CivilizationResiliencePosture."""

    def test_default_construction(self) -> None:
        obj = CivilizationResiliencePosture()
        assert obj.posture_id == "CRP-0001"
        assert obj.resilience_score == 0.0
        assert obj.recovery_capability_pct == 0.0
        assert obj.adaptation_capacity == 0.0
        assert obj.shock_absorption == 0.0
        assert obj.resilience_trajectory == "STABLE"


class TestAutonomousEvolutionReadinessDefaults:
    """Verify defaults for AutonomousEvolutionReadiness."""

    def test_default_construction(self) -> None:
        obj = AutonomousEvolutionReadiness()
        assert obj.readiness_id == "AER-0001"
        assert obj.current_autonomy_level == 0.0
        assert obj.projected_autonomy_30d == 0.0
        assert obj.projected_autonomy_90d == 0.0
        assert obj.evolution_gates == []
        assert obj.readiness_score == 0.0


class TestCivilizationCommandReportDefaults:
    """Verify defaults for CivilizationCommandReport."""

    def test_default_construction(self) -> None:
        obj = CivilizationCommandReport()
        assert obj.report_id.startswith("ECC-")
        assert isinstance(obj.generated_at, datetime)
        assert isinstance(obj.command_posture, CivilizationCommandPosture)
        assert isinstance(obj.intelligence_atlas, SovereignIntelligenceAtlas)
        assert isinstance(obj.stability_map, ConstitutionalStabilityMap)
        assert isinstance(obj.entropy_heatmap, EcosystemEntropyHeatmap)
        assert isinstance(obj.treaty_matrix, GovernanceTreatyMatrix)
        assert isinstance(obj.existential_dashboard, ExistentialRiskDashboard)
        assert isinstance(obj.resilience_posture, CivilizationResiliencePosture)
        assert isinstance(obj.evolution_readiness, AutonomousEvolutionReadiness)
        assert obj.overall_civilization_score == 0.0
        assert obj.summary == "No assessment performed."


# ---------------------------------------------------------------------------
# Component tests — analyze/build/map + to_schema (8 components x 2 tests)
# ---------------------------------------------------------------------------

class TestCivilizationPostureAnalyzer:
    """Tests for CivilizationPostureAnalyzer."""

    def test_analyze_with_data(self) -> None:
        analyzer = CivilizationPostureAnalyzer()
        result = analyzer.analyze({
            "posture_id": "CCP-TEST",
            "civilization_regions": 10,
            "stable_regions": 8,
            "degraded_regions": 2,
            "critical_regions": 0,
            "posture_trend": "IMPROVING",
        })
        assert result["posture_id"] == "CCP-TEST"
        assert result["stable_regions"] == 8
        assert result["degraded_regions"] == 2
        assert result["critical_regions"] == 0
        # With degraded present, expected DEGRADING
        assert result["overall_status"] == "DEGRADING"

    def test_to_schema(self) -> None:
        analyzer = CivilizationPostureAnalyzer()
        schema = analyzer.to_schema({"stable_regions": 5, "degraded_regions": 0, "critical_regions": 0})
        assert isinstance(schema, CivilizationCommandPosture)
        assert schema.overall_status == "OPTIMAL"
        assert schema.stable_regions == 5


class TestSovereignIntelligenceAtlasBuilder:
    """Tests for SovereignIntelligenceAtlasBuilder."""

    def test_build_with_data(self) -> None:
        builder = SovereignIntelligenceAtlasBuilder()
        result = builder.build({
            "atlas_id": "SIA-TEST",
            "mapped_regions": 10,
            "total_intelligence_nodes": 50,
            "unmapped_zones": ["zone-a", "zone-b"],
        })
        assert result["atlas_id"] == "SIA-TEST"
        assert result["intelligence_density"] == 5.0
        assert result["atlas_completeness_pct"] == pytest.approx(83.33, rel=0.1)
        assert len(result["unmapped_zones"]) == 2

    def test_to_schema(self) -> None:
        builder = SovereignIntelligenceAtlasBuilder()
        schema = builder.to_schema({"mapped_regions": 4, "total_intelligence_nodes": 20})
        assert isinstance(schema, SovereignIntelligenceAtlas)
        assert schema.intelligence_density == 5.0


class TestConstitutionalStabilityMapper:
    """Tests for ConstitutionalStabilityMapper."""

    def test_map_with_data(self) -> None:
        mapper = ConstitutionalStabilityMapper()
        result = mapper.map({
            "map_id": "CSM-TEST",
            "tracked_constitutions": 10,
            "stable_count": 6,
            "drifting_count": 3,
            "unstable_count": 1,
            "stability_heatmap": {"constitution-a": 85.0},
        })
        assert result["map_id"] == "CSM-TEST"
        # Score = (6*1 + 3*0.5 + 1*0) / 10 * 100 = 75
        assert result["overall_stability_score"] == 75.0
        assert result["stability_heatmap"] == {"constitution-a": 85.0}

    def test_to_schema(self) -> None:
        mapper = ConstitutionalStabilityMapper()
        schema = mapper.to_schema({"stable_count": 10, "drifting_count": 0, "unstable_count": 0})
        assert isinstance(schema, ConstitutionalStabilityMap)
        assert schema.overall_stability_score == 100.0


class TestEcosystemEntropyHeatmapBuilder:
    """Tests for EcosystemEntropyHeatmapBuilder."""

    def test_build_with_data(self) -> None:
        builder = EcosystemEntropyHeatmapBuilder()
        result = builder.build({
            "heatmap_id": "EEH-TEST",
            "monitored_ecosystems": 3,
            "entropy_levels": {"eco-a": 10.0, "eco-b": 20.0, "eco-c": 30.0},
            "high_entropy_zones": ["eco-c"],
            "entropy_trend": "RISING",
        })
        assert result["heatmap_id"] == "EEH-TEST"
        assert result["heatmap_score"] == 20.0  # (10+20+30)/3
        assert result["entropy_trend"] == "RISING"
        assert result["high_entropy_zones"] == ["eco-c"]

    def test_to_schema(self) -> None:
        builder = EcosystemEntropyHeatmapBuilder()
        schema = builder.to_schema({"entropy_levels": {"a": 5.0}})
        assert isinstance(schema, EcosystemEntropyHeatmap)
        assert schema.heatmap_score == 5.0


class TestGovernanceTreatyMatrixAnalyzer:
    """Tests for GovernanceTreatyMatrixAnalyzer."""

    def test_analyze_with_data(self) -> None:
        analyzer = GovernanceTreatyMatrixAnalyzer()
        result = analyzer.analyze({
            "matrix_id": "GTM-TEST",
            "total_treaties": 20,
            "active_treaties": 18,
            "treaty_violations": 2,
            "pending_ratifications": 3,
        })
        assert result["matrix_id"] == "GTM-TEST"
        # compliance = (18 - 2) / 20 * 100 = 80
        assert result["treaty_compliance_pct"] == 80.0
        assert result["pending_ratifications"] == 3

    def test_to_schema(self) -> None:
        analyzer = GovernanceTreatyMatrixAnalyzer()
        schema = analyzer.to_schema({"total_treaties": 10, "active_treaties": 10, "treaty_violations": 0})
        assert isinstance(schema, GovernanceTreatyMatrix)
        assert schema.treaty_compliance_pct == 100.0


class TestExistentialRiskDashboardBuilder:
    """Tests for ExistentialRiskDashboardBuilder."""

    def test_build_with_data(self) -> None:
        builder = ExistentialRiskDashboardBuilder()
        result = builder.build({
            "dashboard_id": "ERD-TEST",
            "risk_categories": ["nuclear", "pandemic"],
            "severity_distribution": {"critical": 2, "high": 3},
            "mitigated_risks": 8,
            "unmitigated_risks": 2,
        })
        assert result["dashboard_id"] == "ERD-TEST"
        # dashboard_score = mitigated / total * 100 = 8/10 * 100 = 80
        assert result["dashboard_score"] == 80.0
        assert result["risk_categories"] == ["nuclear", "pandemic"]

    def test_to_schema(self) -> None:
        builder = ExistentialRiskDashboardBuilder()
        schema = builder.to_schema({"mitigated_risks": 5, "unmitigated_risks": 0})
        assert isinstance(schema, ExistentialRiskDashboard)
        assert schema.dashboard_score == 100.0


class TestCivilizationResiliencePostureAnalyzer:
    """Tests for CivilizationResiliencePostureAnalyzer."""

    def test_analyze_with_data(self) -> None:
        analyzer = CivilizationResiliencePostureAnalyzer()
        result = analyzer.analyze({
            "posture_id": "CRP-TEST",
            "recovery_capability_pct": 80.0,
            "adaptation_capacity": 70.0,
            "shock_absorption": 60.0,
        })
        assert result["posture_id"] == "CRP-TEST"
        # resilience_score = (80+70+60)/3 = 70.0
        assert result["resilience_score"] == 70.0
        assert result["resilience_trajectory"] == "STABLE"

    def test_to_schema(self) -> None:
        analyzer = CivilizationResiliencePostureAnalyzer()
        schema = analyzer.to_schema({
            "resilience_score": 85.0,
            "recovery_capability_pct": 90.0,
            "adaptation_capacity": 85.0,
            "shock_absorption": 80.0,
        })
        assert isinstance(schema, CivilizationResiliencePosture)
        assert schema.resilience_trajectory == "IMPROVING"


class TestAutonomousEvolutionReadinessAnalyzer:
    """Tests for AutonomousEvolutionReadinessAnalyzer."""

    def test_analyze_with_data(self) -> None:
        analyzer = AutonomousEvolutionReadinessAnalyzer()
        result = analyzer.analyze({
            "readiness_id": "AER-TEST",
            "current_autonomy_level": 50.0,
            "projected_autonomy_30d": 55.0,
            "projected_autonomy_90d": 65.0,
            "evolution_gates": ["gate-alpha", "gate-beta"],
        })
        assert result["readiness_id"] == "AER-TEST"
        # readiness = 50*0.5 + 55*0.3 + 65*0.2 = 25 + 16.5 + 13.0 = 54.5
        assert result["readiness_score"] == 54.5
        assert len(result["evolution_gates"]) == 2

    def test_to_schema(self) -> None:
        analyzer = AutonomousEvolutionReadinessAnalyzer()
        schema = analyzer.to_schema({"current_autonomy_level": 10.0})
        assert isinstance(schema, AutonomousEvolutionReadiness)
        assert schema.projected_autonomy_30d == pytest.approx(10.5, rel=0.01)
        assert schema.projected_autonomy_90d == pytest.approx(11.5, rel=0.01)


# ---------------------------------------------------------------------------
# Engine tests — singleton, assess, empty data
# ---------------------------------------------------------------------------

class TestCivilizationCommandEngine:
    """Tests for the singleton CivilizationCommandEngine."""

    def test_singleton_same_instance(self) -> None:
        """Reset first so tests are isolated."""
        CivilizationCommandEngine.reset_instance()
        e1 = CivilizationCommandEngine()
        e2 = CivilizationCommandEngine()
        assert e1 is e2

    def test_assess_with_empty_data(self) -> None:
        CivilizationCommandEngine.reset_instance()
        engine = CivilizationCommandEngine()
        report = engine.assess({})
        assert isinstance(report, CivilizationCommandReport)
        assert report.report_id.startswith("ECC-")
        assert isinstance(report.command_posture, CivilizationCommandPosture)
        assert isinstance(report.intelligence_atlas, SovereignIntelligenceAtlas)
        assert isinstance(report.stability_map, ConstitutionalStabilityMap)
        assert isinstance(report.entropy_heatmap, EcosystemEntropyHeatmap)
        assert isinstance(report.treaty_matrix, GovernanceTreatyMatrix)
        assert isinstance(report.existential_dashboard, ExistentialRiskDashboard)
        assert isinstance(report.resilience_posture, CivilizationResiliencePosture)
        assert isinstance(report.evolution_readiness, AutonomousEvolutionReadiness)

    def test_assess_with_full_data(self) -> None:
        CivilizationCommandEngine.reset_instance()
        engine = CivilizationCommandEngine()
        report = engine.assess({
            "posture_data": {
                "civilization_regions": 20,
                "stable_regions": 18,
                "degraded_regions": 2,
                "critical_regions": 0,
            },
            "atlas_data": {
                "mapped_regions": 15,
                "total_intelligence_nodes": 150,
            },
            "stability_data": {
                "stable_count": 12,
                "drifting_count": 3,
                "unstable_count": 0,
            },
            "entropy_data": {
                "entropy_levels": {"e1": 5.0, "e2": 15.0},
            },
            "treaty_data": {
                "total_treaties": 30,
                "active_treaties": 28,
                "treaty_violations": 1,
            },
            "existential_data": {
                "mitigated_risks": 10,
                "unmitigated_risks": 0,
            },
            "resilience_data": {
                "resilience_score": 88.0,
            },
            "evolution_data": {
                "current_autonomy_level": 70.0,
            },
        })
        assert isinstance(report, CivilizationCommandReport)
        assert report.command_posture.stable_regions == 18
        assert report.intelligence_atlas.mapped_regions == 15
        assert report.stability_map.stable_count == 12
        assert report.entropy_heatmap.monitored_ecosystems == 2
        assert report.treaty_matrix.total_treaties == 30
        assert report.existential_dashboard.dashboard_score == 100.0
        assert report.resilience_posture.resilience_score == 88.0
        assert report.evolution_readiness.readiness_score > 0
        assert report.overall_civilization_score > 0
        assert len(report.summary) > 0

    def test_assess_default_none_data(self) -> None:
        CivilizationCommandEngine.reset_instance()
        engine = CivilizationCommandEngine()
        report = engine.assess(None)
        assert isinstance(report, CivilizationCommandReport)
        assert report.overall_civilization_score >= 0


# ---------------------------------------------------------------------------
# Reporter tests — json / markdown / html / grafana
# ---------------------------------------------------------------------------

class TestCivilizationCommandReporter:
    """Tests for the CivilizationCommandReporter export methods."""

    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        CivilizationCommandEngine.reset_instance()
        engine = CivilizationCommandEngine()
        self.report = engine.assess({
            "posture_data": {"stable_regions": 10},
            "atlas_data": {"mapped_regions": 8, "total_intelligence_nodes": 80},
            "stability_data": {"stable_count": 7, "drifting_count": 2, "unstable_count": 1},
            "entropy_data": {"entropy_levels": {"e1": 12.0}},
            "treaty_data": {"total_treaties": 5, "active_treaties": 5, "treaty_violations": 0},
            "existential_data": {"mitigated_risks": 6, "unmitigated_risks": 0},
            "resilience_data": {"resilience_score": 90.0},
            "evolution_data": {"current_autonomy_level": 60.0},
        })
        self.reporter = CivilizationCommandReporter()

    def test_export_json(self) -> None:
        result = self.reporter.export_json(self.report)
        assert isinstance(result, str)
        data = json.loads(result)
        assert data["report_id"].startswith("ECC-")
        assert "command_posture" in data
        assert "overall_civilization_score" in data

    def test_export_markdown(self) -> None:
        result = self.reporter.export_markdown(self.report)
        assert isinstance(result, str)
        assert "# Civilization Command Report" in result
        assert self.report.report_id in result
        assert "## Summary" in result
        assert "## Resilience Posture" in result

    def test_export_html(self) -> None:
        result = self.reporter.export_html(self.report)
        assert isinstance(result, str)
        assert "<!DOCTYPE html>" in result
        assert "<title>ECC Report" in result
        assert self.report.report_id in result

    def test_export_grafana_json(self) -> None:
        result = self.reporter.export_grafana_json(self.report)
        assert isinstance(result, str)
        data = json.loads(result)
        assert "dashboard" in data
        dashboard = data["dashboard"]
        assert dashboard["title"] == "ECC Civilization Command Dashboard"
        assert len(dashboard["panels"]) == 9
        assert dashboard["panels"][0]["title"] == "Overall Civilization Score"
