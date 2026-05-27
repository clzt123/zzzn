"""tests/unit/test_continuum_command.py -- tests for continuum command (Phase 9)"""

from __future__ import annotations

import json

import pytest

from executive.continuum_command.schemas import (
    AutonomousContinuityReadiness,
    CivilizationContinuityAtlas,
    ConstitutionalEvolutionTopology,
    ContinuumCommandCenter,
    ContinuumCommandReport,
    EcosystemSurvivabilityDashboard,
    ExistentialGovernanceHeatmap,
    LongHorizonResiliencePosture,
    SupraIntelligenceCoordinationMap,
)
from executive.continuum_command.command_center import ContinuumCommandCenterAnalyzer
from executive.continuum_command.continuity_atlas import (
    CivilizationContinuityAtlasBuilder,
)
from executive.continuum_command.existential_heatmap import (
    ExistentialGovernanceHeatmapBuilder,
)
from executive.continuum_command.survivability_dashboard import (
    EcosystemSurvivabilityDashboardBuilder,
)
from executive.continuum_command.evolution_topology import (
    ConstitutionalEvolutionTopologyMapper,
)
from executive.continuum_command.coordination_map import (
    SupraIntelligenceCoordinationMapBuilder,
)
from executive.continuum_command.resilience_posture import (
    LongHorizonResiliencePostureAnalyzer,
)
from executive.continuum_command.continuity_readiness import (
    AutonomousContinuityReadinessAnalyzer,
)
from executive.continuum_command.engine import ContinuumCommandEngine
from executive.continuum_command.reporter import ContinuumCommandReporter


# ============================================================================
# Schema Tests (9 tests)
# ============================================================================


class TestContinuumCommandSchemas:
    """Tests for all 9 Pydantic v2 schema classes."""

    def test_command_center_defaults(self):
        """ContinuumCommandCenter creates with sensible defaults."""
        c = ContinuumCommandCenter()
        assert c.command_id.startswith("ECCX-CCC-")
        assert c.active_continuum_regions == 0
        assert c.command_status == "STANDBY"
        assert c.continuum_alert_level == "NORMAL"
        assert c.last_command_update is not None
        assert c.__version__ == "1.0.0"

    def test_continuity_atlas_defaults(self):
        """CivilizationContinuityAtlas creates with sensible defaults."""
        a = CivilizationContinuityAtlas()
        assert a.atlas_id.startswith("ECCX-CCA-")
        assert a.mapped_civilizations == 0
        assert a.continuity_paths == []
        assert a.atlas_completeness == 0.0
        assert a.atlas_health == 0.0
        assert a.__version__ == "1.0.0"

    def test_existential_heatmap_defaults(self):
        """ExistentialGovernanceHeatmap creates with sensible defaults."""
        h = ExistentialGovernanceHeatmap()
        assert h.heatmap_id.startswith("ECCX-EGH-")
        assert h.high_risk_zones == []
        assert h.medium_risk_zones == []
        assert h.low_risk_zones == []
        assert h.heatmap_coverage == 0.0
        assert h.__version__ == "1.0.0"

    def test_survivability_dashboard_defaults(self):
        """EcosystemSurvivabilityDashboard creates with sensible defaults."""
        d = EcosystemSurvivabilityDashboard()
        assert d.dashboard_id.startswith("ECCX-ESD-")
        assert d.tracked_ecosystems == 0
        assert d.critical_ecosystems == 0
        assert d.survivability_trend == "STABLE"
        assert d.dashboard_score == 0.0
        assert d.__version__ == "1.0.0"

    def test_evolution_topology_defaults(self):
        """ConstitutionalEvolutionTopology creates with sensible defaults."""
        t = ConstitutionalEvolutionTopology()
        assert t.topology_id.startswith("ECCX-CET-")
        assert t.evolution_nodes == []
        assert t.evolution_branches == 0
        assert t.topology_coherence == 0.0
        assert t.convergence_patterns == []
        assert t.__version__ == "1.0.0"

    def test_coordination_map_defaults(self):
        """SupraIntelligenceCoordinationMap creates with sensible defaults."""
        m = SupraIntelligenceCoordinationMap()
        assert m.map_id.startswith("ECCX-SIC-")
        assert m.coordinated_intelligences == 0
        assert m.coordination_channels == 0
        assert m.sync_health == 0.0
        assert m.map_resolution == 0.0
        assert m.__version__ == "1.0.0"

    def test_resilience_posture_defaults(self):
        """LongHorizonResiliencePosture creates with sensible defaults."""
        p = LongHorizonResiliencePosture()
        assert p.posture_id.startswith("ECCX-LHR-")
        assert p.resilience_dimensions == []
        assert p.long_term_resilience == 0.0
        assert p.posture_trend == "STABLE"
        assert p.posture_assessed_at is not None
        assert p.__version__ == "1.0.0"

    def test_continuity_readiness_defaults(self):
        """AutonomousContinuityReadiness creates with sensible defaults."""
        r = AutonomousContinuityReadiness()
        assert r.readiness_id.startswith("ECCX-ACR-")
        assert r.autonomous_capabilities == []
        assert r.readiness_percentage == 0.0
        assert r.critical_gaps == []
        assert r.readiness_trajectory == "STABLE"
        assert r.__version__ == "1.0.0"

    def test_report_schema_defaults(self):
        """ContinuumCommandReport creates with defaults and None sub-reports."""
        r = ContinuumCommandReport()
        assert r.report_id.startswith("ECCX-RPT-")
        assert r.generated_at is not None
        assert r.command_center is None
        assert r.continuity_atlas is None
        assert r.existential_heatmap is None
        assert r.survivability_dashboard is None
        assert r.evolution_topology is None
        assert r.coordination_map is None
        assert r.resilience_posture is None
        assert r.continuity_readiness is None
        assert r.overall_continuum_command_score == 0.0
        assert r.summary == "No assessment performed."
        assert r.__version__ == "1.0.0"


# ============================================================================
# Component Class Tests (16 tests -- ~2 per component)
# ============================================================================


class TestCommandCenterAnalyzer:
    """Tests for ContinuumCommandCenterAnalyzer."""

    def test_analyze_default_empty(self):
        """Analyze with no data returns default dict."""
        analyzer = ContinuumCommandCenterAnalyzer()
        result = analyzer.analyze()
        assert isinstance(result, dict)
        assert result["active_continuum_regions"] == 0
        assert result["command_status"] == "STANDBY"
        assert "command_hash" in result

    def test_analyze_with_data(self):
        """Analyze with provided data computes status correctly."""
        analyzer = ContinuumCommandCenterAnalyzer()
        result = analyzer.analyze({"active_continuum_regions": 30, "command_status": "OPERATIONAL"})
        assert result["active_continuum_regions"] == 30
        assert result["command_status"] == "OPERATIONAL"

    def test_to_schema_returns_instance(self):
        """to_schema returns a ContinuumCommandCenter instance."""
        analyzer = ContinuumCommandCenterAnalyzer()
        schema_obj = analyzer.to_schema({"active_continuum_regions": 55})
        assert isinstance(schema_obj, ContinuumCommandCenter)
        assert schema_obj.active_continuum_regions == 55
        assert schema_obj.command_status == "FULLY_OPERATIONAL"


class TestContinuityAtlasBuilder:
    """Tests for CivilizationContinuityAtlasBuilder."""

    def test_analyze_default_empty(self):
        """Analyze with no data returns default dict."""
        builder = CivilizationContinuityAtlasBuilder()
        result = builder.analyze()
        assert isinstance(result, dict)
        assert result["mapped_civilizations"] == 0
        assert result["atlas_health"] == 0.0
        assert "atlas_hash" in result

    def test_analyze_with_data(self):
        """Analyze with provided data computes atlas metrics."""
        builder = CivilizationContinuityAtlasBuilder()
        result = builder.analyze({
            "mapped_civilizations": 10,
            "continuity_paths": ["path-a", "path-b", "path-c"],
        })
        assert result["mapped_civilizations"] == 10
        assert len(result["continuity_paths"]) == 3
        assert result["atlas_health"] > 0.0

    def test_to_schema_returns_instance(self):
        """to_schema returns a CivilizationContinuityAtlas instance."""
        builder = CivilizationContinuityAtlasBuilder()
        schema_obj = builder.to_schema()
        assert isinstance(schema_obj, CivilizationContinuityAtlas)


class TestExistentialHeatmapBuilder:
    """Tests for ExistentialGovernanceHeatmapBuilder."""

    def test_analyze_default_empty(self):
        """Analyze with no data returns default dict."""
        builder = ExistentialGovernanceHeatmapBuilder()
        result = builder.analyze()
        assert isinstance(result, dict)
        assert result["high_risk_zones"] == []
        assert "heatmap_hash" in result

    def test_analyze_with_zone_data(self):
        """Analyze with zone data computes coverage correctly."""
        builder = ExistentialGovernanceHeatmapBuilder()
        result = builder.analyze({
            "high_risk_zones": ["zone-a"],
            "medium_risk_zones": ["zone-b", "zone-c"],
            "low_risk_zones": ["zone-d", "zone-e", "zone-f"],
        })
        assert len(result["high_risk_zones"]) == 1
        assert len(result["medium_risk_zones"]) == 2
        assert len(result["low_risk_zones"]) == 3
        assert result["heatmap_coverage"] > 0.0


class TestSurvivabilityDashboardBuilder:
    """Tests for EcosystemSurvivabilityDashboardBuilder."""

    def test_analyze_computes_trend(self):
        """Analyze computes survivability trend from critical ratio."""
        builder = EcosystemSurvivabilityDashboardBuilder()
        result = builder.analyze({
            "tracked_ecosystems": 10,
            "critical_ecosystems": 5,
        })
        assert result["survivability_trend"] == "CRITICAL"

    def test_to_schema_returns_instance(self):
        """to_schema returns an EcosystemSurvivabilityDashboard instance."""
        builder = EcosystemSurvivabilityDashboardBuilder()
        schema_obj = builder.to_schema()
        assert isinstance(schema_obj, EcosystemSurvivabilityDashboard)


class TestEvolutionTopologyMapper:
    """Tests for ConstitutionalEvolutionTopologyMapper."""

    def test_analyze_default_empty(self):
        """Analyze with no data returns default dict."""
        mapper = ConstitutionalEvolutionTopologyMapper()
        result = mapper.analyze()
        assert isinstance(result, dict)
        assert result["evolution_nodes"] == []
        assert result["evolution_branches"] == 0
        assert "topology_hash" in result

    def test_analyze_with_node_data(self):
        """Analyze with nodes computes coherence."""
        mapper = ConstitutionalEvolutionTopologyMapper()
        result = mapper.analyze({
            "evolution_nodes": ["node-a", "node-b", "node-c"],
            "evolution_branches": 1,
            "convergence_patterns": ["pattern-1"],
        })
        assert len(result["evolution_nodes"]) == 3
        assert result["evolution_branches"] == 1


class TestCoordinationMapBuilder:
    """Tests for SupraIntelligenceCoordinationMapBuilder."""

    def test_analyze_computes_sync(self):
        """Analyze computes sync health from coordination channels."""
        builder = SupraIntelligenceCoordinationMapBuilder()
        result = builder.analyze({
            "coordinated_intelligences": 10,
            "coordination_channels": 20,
        })
        assert result["coordinated_intelligences"] == 10
        assert result["coordination_channels"] == 20
        assert result["sync_health"] > 0.0

    def test_to_schema_returns_instance(self):
        """to_schema returns a SupraIntelligenceCoordinationMap instance."""
        builder = SupraIntelligenceCoordinationMapBuilder()
        schema_obj = builder.to_schema()
        assert isinstance(schema_obj, SupraIntelligenceCoordinationMap)


class TestResiliencePostureAnalyzer:
    """Tests for LongHorizonResiliencePostureAnalyzer."""

    def test_analyze_computes_trend(self):
        """Analyze computes posture trend from resilience score."""
        analyzer = LongHorizonResiliencePostureAnalyzer()
        result = analyzer.analyze({
            "resilience_dimensions": ["redundancy", "adaptation", "recovery"],
            "long_term_resilience": 85.0,
        })
        assert len(result["resilience_dimensions"]) == 3
        assert result["posture_trend"] == "IMPROVING"

    def test_to_schema_returns_instance(self):
        """to_schema returns a LongHorizonResiliencePosture instance."""
        analyzer = LongHorizonResiliencePostureAnalyzer()
        schema_obj = analyzer.to_schema()
        assert isinstance(schema_obj, LongHorizonResiliencePosture)


class TestContinuityReadinessAnalyzer:
    """Tests for AutonomousContinuityReadinessAnalyzer."""

    def test_analyze_computes_percentage(self):
        """Analyze computes readiness percentage from capabilities."""
        analyzer = AutonomousContinuityReadinessAnalyzer()
        result = analyzer.analyze({
            "autonomous_capabilities": ["self-healing", "auto-scale", "drift-recovery"],
            "critical_gaps": ["manual-override"],
        })
        assert len(result["autonomous_capabilities"]) == 3
        assert result["readiness_percentage"] == 75.0
        assert result["readiness_trajectory"] == "IMPROVING"

    def test_to_schema_returns_instance(self):
        """to_schema returns an AutonomousContinuityReadiness instance."""
        analyzer = AutonomousContinuityReadinessAnalyzer()
        schema_obj = analyzer.to_schema()
        assert isinstance(schema_obj, AutonomousContinuityReadiness)


# ============================================================================
# Engine Tests (4 tests)
# ============================================================================


class TestContinuumCommandEngine:
    """Tests for ContinuumCommandEngine singleton."""

    def test_singleton(self):
        """Engine is a singleton -- same instance returned each time."""
        engine1 = ContinuumCommandEngine()
        engine2 = ContinuumCommandEngine()
        assert engine1 is engine2

    def test_reset_instance(self):
        """reset_instance clears the singleton."""
        engine1 = ContinuumCommandEngine()
        ContinuumCommandEngine.reset_instance()
        engine2 = ContinuumCommandEngine()
        assert engine1 is not engine2

    def test_assess_empty_data(self):
        """Assess with no data returns a full ContinuumCommandReport."""
        ContinuumCommandEngine.reset_instance()
        engine = ContinuumCommandEngine()
        report = engine.assess()
        assert isinstance(report, ContinuumCommandReport)
        assert report.report_id.startswith("ECCX-")
        assert report.command_center is not None
        assert report.continuity_atlas is not None
        assert report.existential_heatmap is not None
        assert report.survivability_dashboard is not None
        assert report.evolution_topology is not None
        assert report.coordination_map is not None
        assert report.resilience_posture is not None
        assert report.continuity_readiness is not None
        assert 0.0 <= report.overall_continuum_command_score <= 100.0
        assert len(report.summary) > 0

    def test_assess_with_full_data(self):
        """Assess with full data produces a scored report."""
        ContinuumCommandEngine.reset_instance()
        engine = ContinuumCommandEngine()
        data = {
            "command_center_data": {"active_continuum_regions": 50},
            "continuity_atlas_data": {
                "mapped_civilizations": 20,
                "continuity_paths": ["cp1", "cp2", "cp3", "cp4", "cp5"],
            },
            "existential_heatmap_data": {
                "high_risk_zones": ["hr1"],
                "medium_risk_zones": ["mr1", "mr2"],
                "low_risk_zones": ["lr1", "lr2", "lr3", "lr4"],
            },
            "survivability_dashboard_data": {
                "tracked_ecosystems": 40,
                "critical_ecosystems": 5,
            },
            "evolution_topology_data": {
                "evolution_nodes": ["n1", "n2", "n3"],
                "evolution_branches": 2,
                "convergence_patterns": ["cp1", "cp2"],
            },
            "coordination_map_data": {
                "coordinated_intelligences": 20,
                "coordination_channels": 40,
            },
            "resilience_posture_data": {
                "resilience_dimensions": ["d1", "d2", "d3", "d4"],
                "long_term_resilience": 75.0,
            },
            "continuity_readiness_data": {
                "autonomous_capabilities": ["c1", "c2", "c3", "c4"],
                "critical_gaps": [],
            },
        }
        report = engine.assess(data)
        assert isinstance(report, ContinuumCommandReport)
        assert report.overall_continuum_command_score > 50.0
        assert report.command_center is not None
        assert report.command_center.active_continuum_regions == 50
        assert report.continuity_atlas is not None
        assert report.continuity_atlas.mapped_civilizations == 20


# ============================================================================
# Reporter Tests (4 tests)
# ============================================================================


class TestContinuumCommandReporter:
    """Tests for ContinuumCommandReporter export formats."""

    @pytest.fixture
    def sample_report(self) -> ContinuumCommandReport:
        """Build a sample report for reporter tests."""
        ContinuumCommandEngine.reset_instance()
        engine = ContinuumCommandEngine()
        return engine.assess({
            "command_center_data": {"active_continuum_regions": 30},
            "continuity_atlas_data": {
                "mapped_civilizations": 15,
                "continuity_paths": ["cp-a", "cp-b", "cp-c"],
            },
            "existential_heatmap_data": {
                "high_risk_zones": ["hr-zone-1"],
                "medium_risk_zones": ["mr-zone-1", "mr-zone-2"],
                "low_risk_zones": ["lr-zone-1"],
            },
            "survivability_dashboard_data": {
                "tracked_ecosystems": 20,
                "critical_ecosystems": 2,
            },
            "evolution_topology_data": {
                "evolution_nodes": ["n-a", "n-b"],
                "evolution_branches": 1,
                "convergence_patterns": ["conv-1"],
            },
            "coordination_map_data": {
                "coordinated_intelligences": 8,
                "coordination_channels": 16,
            },
            "resilience_posture_data": {
                "resilience_dimensions": ["redundancy", "adaptation", "recovery", "foresight"],
                "long_term_resilience": 80.0,
            },
            "continuity_readiness_data": {
                "autonomous_capabilities": ["auto-heal", "drift-detect", "self-optimize"],
                "critical_gaps": ["interstellar-sync"],
            },
        })

    def test_export_json_valid(self, sample_report):
        """JSON export produces valid parseable JSON."""
        reporter = ContinuumCommandReporter()
        json_str = reporter.export_json(sample_report)
        assert isinstance(json_str, str)
        assert len(json_str) > 0
        data = json.loads(json_str)
        assert "report_id" in data
        assert data["report_id"].startswith("ECCX-")

    def test_export_markdown(self, sample_report):
        """Markdown export produces a non-empty string with sections."""
        reporter = ContinuumCommandReporter()
        md_str = reporter.export_markdown(sample_report)
        assert isinstance(md_str, str)
        assert "# Continuum Command Report" in md_str
        assert "## Summary" in md_str
        assert "## Command Center" in md_str
        assert "## Continuity Atlas" in md_str
        assert "## Existential Governance Heatmap" in md_str
        assert "## Ecosystem Survivability Dashboard" in md_str
        assert "## Constitutional Evolution Topology" in md_str
        assert "## Supra-Intelligence Coordination Map" in md_str
        assert "## Long-Horizon Resilience Posture" in md_str
        assert "## Autonomous Continuity Readiness" in md_str

    def test_export_html(self, sample_report):
        """HTML export produces valid HTML with key elements."""
        reporter = ContinuumCommandReporter()
        html_str = reporter.export_html(sample_report)
        assert isinstance(html_str, str)
        assert "<!DOCTYPE html>" in html_str
        assert "<title>ECCX Report" in html_str
        assert "<h1>Continuum Command Report</h1>" in html_str
        assert "overall_continuum_command_score" not in html_str.lower()  # score rendered as number
        assert "<body>" in html_str
        assert "</html>" in html_str

    def test_export_grafana_json(self, sample_report):
        """Grafana JSON export produces valid dashboard JSON."""
        reporter = ContinuumCommandReporter()
        grafana_str = reporter.export_grafana_json(sample_report)
        assert isinstance(grafana_str, str)
        data = json.loads(grafana_str)
        assert "dashboard" in data
        assert data["dashboard"]["title"] == "Continuum Command Dashboard"
        assert "panels" in data["dashboard"]
        assert len(data["dashboard"]["panels"]) == 10

    def test_export_json_with_custom_indent(self, sample_report):
        """JSON export respects custom indent."""
        reporter = ContinuumCommandReporter()
        json_str = reporter.export_json(sample_report, indent=4)
        data = json.loads(json_str)
        assert "report_id" in data
