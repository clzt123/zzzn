"""Tests for the EMC (Executive Meta-Command) package.

Covers: 9 schema defaults, 8 components (analyze/build/map + to_schema),
engine (singleton + thread-safety + assess empty/full/None), reporter (json + md + html + grafana).
"""

from __future__ import annotations

import json
import threading
from datetime import datetime

import pytest

from executive.meta_command.civilization_posture import (
    LongHorizonCivilizationPostureAnalyzer,
)
from executive.meta_command.coherence_heatmap import CivilizationCoherenceHeatmapBuilder
from executive.meta_command.command_center import MetaCivilizationCommandCenterAnalyzer
from executive.meta_command.engine import MetaCommandEngine, PREFIX
from executive.meta_command.governance_atlas import TranscendentGovernanceAtlasBuilder
from executive.meta_command.immortality_topology import (
    ConstitutionalImmortalityTopologyMapper,
)
from executive.meta_command.reporter import MetaCommandReporter
from executive.meta_command.schemas import (
    AutonomousTranscendenceReadiness,
    CivilizationCoherenceHeatmap,
    ConstitutionalImmortalityTopology,
    EcosystemTranscendenceDashboard,
    ExistentialSurvivabilityMatrix,
    LongHorizonCivilizationPosture,
    MetaCivilizationCommandCenter,
    MetaCommandReport,
    TranscendentGovernanceAtlas,
)
from executive.meta_command.survivability_matrix import (
    ExistentialSurvivabilityMatrixBuilder,
)
from executive.meta_command.transcendence_dashboard import (
    EcosystemTranscendenceDashboardBuilder,
)
from executive.meta_command.transcendence_readiness import (
    AutonomousTranscendenceReadinessAnalyzer,
)


# ---------------------------------------------------------------------------
# Schema default-construction tests (9)
# ---------------------------------------------------------------------------

class TestMetaCivilizationCommandCenterDefaults:
    """Verify defaults for MetaCivilizationCommandCenter."""

    def test_default_construction(self) -> None:
        obj = MetaCivilizationCommandCenter()
        assert obj.__version__ == "1.0.0"
        assert obj.command_id.startswith("EMC-CMD-")
        assert obj.active_meta_regions == 0
        assert obj.command_status == "STANDBY"
        assert obj.meta_alert_level == "GREEN"
        assert isinstance(obj.last_command_update, datetime)


class TestTranscendentGovernanceAtlasDefaults:
    """Verify defaults for TranscendentGovernanceAtlas."""

    def test_default_construction(self) -> None:
        obj = TranscendentGovernanceAtlas()
        assert obj.__version__ == "1.0.0"
        assert obj.atlas_id.startswith("EMC-ATL-")
        assert obj.mapped_meta_civilizations == 0
        assert obj.transcendence_paths == []
        assert obj.atlas_completeness == 0.0
        assert obj.atlas_coverage_score == 0.0


class TestCivilizationCoherenceHeatmapDefaults:
    """Verify defaults for CivilizationCoherenceHeatmap."""

    def test_default_construction(self) -> None:
        obj = CivilizationCoherenceHeatmap()
        assert obj.__version__ == "1.0.0"
        assert obj.heatmap_id.startswith("EMC-CHM-")
        assert obj.high_coherence_zones == []
        assert obj.low_coherence_zones == []
        assert obj.critical_fragmentation_zones == []
        assert obj.heatmap_resolution == 0.0


class TestConstitutionalImmortalityTopologyDefaults:
    """Verify defaults for ConstitutionalImmortalityTopology."""

    def test_default_construction(self) -> None:
        obj = ConstitutionalImmortalityTopology()
        assert obj.__version__ == "1.0.0"
        assert obj.topology_id.startswith("EMC-TOP-")
        assert obj.immortality_nodes == []
        assert obj.immortality_branches == 0
        assert obj.topology_health == 0.0
        assert obj.convergence_index == 0.0


class TestEcosystemTranscendenceDashboardDefaults:
    """Verify defaults for EcosystemTranscendenceDashboard."""

    def test_default_construction(self) -> None:
        obj = EcosystemTranscendenceDashboard()
        assert obj.__version__ == "1.0.0"
        assert obj.dashboard_id.startswith("EMC-DSH-")
        assert obj.transcending_ecosystems == 0
        assert obj.stagnant_ecosystems == 0
        assert obj.transcendence_trend == "STABLE"
        assert obj.dashboard_completeness == 0.0


class TestExistentialSurvivabilityMatrixDefaults:
    """Verify defaults for ExistentialSurvivabilityMatrix."""

    def test_default_construction(self) -> None:
        obj = ExistentialSurvivabilityMatrix()
        assert obj.__version__ == "1.0.0"
        assert obj.matrix_id.startswith("EMC-MTX-")
        assert obj.survivability_dimensions == []
        assert obj.dimensional_scores == []
        assert obj.matrix_density == 0.0
        assert obj.overall_survivability == 0.0


class TestAutonomousTranscendenceReadinessDefaults:
    """Verify defaults for AutonomousTranscendenceReadiness."""

    def test_default_construction(self) -> None:
        obj = AutonomousTranscendenceReadiness()
        assert obj.__version__ == "1.0.0"
        assert obj.readiness_id.startswith("EMC-RDY-")
        assert obj.readiness_capabilities == []
        assert obj.readiness_percentage == 0.0
        assert obj.critical_readiness_gaps == []
        assert obj.readiness_trajectory == "STABLE"


class TestLongHorizonCivilizationPostureDefaults:
    """Verify defaults for LongHorizonCivilizationPosture."""

    def test_default_construction(self) -> None:
        obj = LongHorizonCivilizationPosture()
        assert obj.__version__ == "1.0.0"
        assert obj.posture_id.startswith("EMC-POS-")
        assert obj.posture_dimensions == []
        assert obj.long_term_stability == 0.0
        assert obj.posture_trend == "STABLE"
        assert isinstance(obj.posture_assessed_at, datetime)


class TestMetaCommandReportDefaults:
    """Verify defaults for MetaCommandReport."""

    def test_default_construction(self) -> None:
        obj = MetaCommandReport()
        assert obj.report_id.startswith("EMC-")
        assert isinstance(obj.generated_at, datetime)
        assert obj.command_center is None
        assert obj.governance_atlas is None
        assert obj.coherence_heatmap is None
        assert obj.immortality_topology is None
        assert obj.transcendence_dashboard is None
        assert obj.survivability_matrix is None
        assert obj.transcendence_readiness is None
        assert obj.civilization_posture is None
        assert obj.overall_meta_command_score == 0.0
        assert obj.summary == "No assessment performed."


# ---------------------------------------------------------------------------
# Component tests — analyze/build/map (8 tests)
# ---------------------------------------------------------------------------

class TestMetaCivilizationCommandCenterAnalyzer:
    """Tests for MetaCivilizationCommandCenterAnalyzer."""

    def test_analyze_with_data(self) -> None:
        analyzer = MetaCivilizationCommandCenterAnalyzer()
        result = analyzer.analyze({
            "active_meta_regions": 15,
            "meta_alert_level": "YELLOW",
        })
        assert result["active_meta_regions"] == 15
        assert result["command_status"] == "FULLY_OPERATIONAL"
        assert result["meta_alert_level"] == "YELLOW"

    def test_to_schema(self) -> None:
        analyzer = MetaCivilizationCommandCenterAnalyzer()
        schema = analyzer.to_schema({"active_meta_regions": 7})
        assert isinstance(schema, MetaCivilizationCommandCenter)
        assert schema.command_status == "PARTIALLY_OPERATIONAL"
        assert schema.active_meta_regions == 7


class TestTranscendentGovernanceAtlasBuilder:
    """Tests for TranscendentGovernanceAtlasBuilder."""

    def test_build_with_data(self) -> None:
        builder = TranscendentGovernanceAtlasBuilder()
        result = builder.build({
            "mapped_meta_civilizations": 50,
            "transcendence_paths": ["path-alpha", "path-beta", "path-gamma"],
        })
        assert result["mapped_meta_civilizations"] == 50
        assert result["atlas_completeness"] == 50.0
        assert result["atlas_coverage_score"] == 30.0
        assert len(result["transcendence_paths"]) == 3

    def test_to_schema(self) -> None:
        builder = TranscendentGovernanceAtlasBuilder()
        schema = builder.to_schema({"mapped_meta_civilizations": 25})
        assert isinstance(schema, TranscendentGovernanceAtlas)
        assert schema.atlas_completeness == 25.0
        assert schema.mapped_meta_civilizations == 25


class TestCivilizationCoherenceHeatmapBuilder:
    """Tests for CivilizationCoherenceHeatmapBuilder."""

    def test_build_with_data(self) -> None:
        builder = CivilizationCoherenceHeatmapBuilder()
        result = builder.build({
            "high_coherence_zones": ["zone-1", "zone-2", "zone-3"],
            "low_coherence_zones": ["zone-4"],
            "critical_fragmentation_zones": ["zone-5", "zone-6"],
        })
        assert len(result["high_coherence_zones"]) == 3
        assert len(result["low_coherence_zones"]) == 1
        assert len(result["critical_fragmentation_zones"]) == 2
        # total_zones = 6, resolution = 6 * 5 = 30
        assert result["heatmap_resolution"] == 30.0

    def test_to_schema(self) -> None:
        builder = CivilizationCoherenceHeatmapBuilder()
        schema = builder.to_schema({
            "high_coherence_zones": ["z1", "z2"],
        })
        assert isinstance(schema, CivilizationCoherenceHeatmap)
        assert schema.heatmap_resolution == 10.0


class TestConstitutionalImmortalityTopologyMapper:
    """Tests for ConstitutionalImmortalityTopologyMapper."""

    def test_map_with_data(self) -> None:
        mapper = ConstitutionalImmortalityTopologyMapper()
        result = mapper.map({
            "immortality_nodes": ["node-a", "node-b", "node-c", "node-d", "node-e"],
        })
        assert len(result["immortality_nodes"]) == 5
        # branches = (5 // 2) + (5 % 2) = 2 + 1 = 3
        assert result["immortality_branches"] == 3
        # health = min(100, 5 * 10) = 50
        assert result["topology_health"] == 50.0

    def test_to_schema(self) -> None:
        mapper = ConstitutionalImmortalityTopologyMapper()
        schema = mapper.to_schema({
            "immortality_nodes": ["n1", "n2", "n3"],
        })
        assert isinstance(schema, ConstitutionalImmortalityTopology)
        assert schema.immortality_branches == 2


class TestEcosystemTranscendenceDashboardBuilder:
    """Tests for EcosystemTranscendenceDashboardBuilder."""

    def test_build_with_data(self) -> None:
        builder = EcosystemTranscendenceDashboardBuilder()
        result = builder.build({
            "transcending_ecosystems": 8,
            "stagnant_ecosystems": 2,
        })
        assert result["transcending_ecosystems"] == 8
        assert result["stagnant_ecosystems"] == 2
        # completeness = 8/10 * 100 = 80
        assert result["dashboard_completeness"] == 80.0
        # ratio = 0.8 => ASCENDING
        assert result["transcendence_trend"] == "ASCENDING"

    def test_to_schema(self) -> None:
        builder = EcosystemTranscendenceDashboardBuilder()
        schema = builder.to_schema({
            "transcending_ecosystems": 3,
            "stagnant_ecosystems": 7,
        })
        assert isinstance(schema, EcosystemTranscendenceDashboard)
        assert schema.transcendence_trend == "DECLINING"


class TestExistentialSurvivabilityMatrixBuilder:
    """Tests for ExistentialSurvivabilityMatrixBuilder."""

    def test_build_with_data(self) -> None:
        builder = ExistentialSurvivabilityMatrixBuilder()
        result = builder.build({
            "survivability_dimensions": [
                "environmental", "economic", "social", "technological",
                "political", "military", "health", "educational",
            ],
            "dimensional_scores": ["85.0", "75.0", "90.0", "60.0"],
        })
        assert len(result["survivability_dimensions"]) == 8
        # matrix_density = 8/10 = 0.8
        assert result["matrix_density"] == 0.8
        # overall_survivability from parsed scores = (85+75+90+60)/4 = 77.5
        assert result["overall_survivability"] == 77.5

    def test_to_schema(self) -> None:
        builder = ExistentialSurvivabilityMatrixBuilder()
        schema = builder.to_schema({
            "survivability_dimensions": ["dim-a", "dim-b"],
            "dimensional_scores": ["90.0", "80.0"],
        })
        assert isinstance(schema, ExistentialSurvivabilityMatrix)
        assert schema.overall_survivability == 85.0


class TestAutonomousTranscendenceReadinessAnalyzer:
    """Tests for AutonomousTranscendenceReadinessAnalyzer."""

    def test_analyze_with_data(self) -> None:
        analyzer = AutonomousTranscendenceReadinessAnalyzer()
        result = analyzer.analyze({
            "readiness_capabilities": [
                "cap-a", "cap-b", "cap-c", "cap-d", "cap-e",
                "cap-f", "cap-g", "cap-h",
            ],
        })
        assert len(result["readiness_capabilities"]) == 8
        # readiness_percentage = 8 * 10 = 80
        assert result["readiness_percentage"] == 80.0
        # 80 >= 80 => ACCELERATING
        assert result["readiness_trajectory"] == "ACCELERATING"

    def test_to_schema(self) -> None:
        analyzer = AutonomousTranscendenceReadinessAnalyzer()
        schema = analyzer.to_schema({
            "readiness_capabilities": ["c1", "c2", "c3"],
        })
        assert isinstance(schema, AutonomousTranscendenceReadiness)
        assert schema.readiness_percentage == 30.0


class TestLongHorizonCivilizationPostureAnalyzer:
    """Tests for LongHorizonCivilizationPostureAnalyzer."""

    def test_analyze_with_data(self) -> None:
        analyzer = LongHorizonCivilizationPostureAnalyzer()
        result = analyzer.analyze({
            "posture_dimensions": [
                "governance", "economy", "technology", "ecology", "culture",
                "defense",
            ],
        })
        assert len(result["posture_dimensions"]) == 6
        # long_term_stability = 6 * 15 = 90
        assert result["long_term_stability"] == 90.0
        # 90 >= 80 => STRENGTHENING
        assert result["posture_trend"] == "STRENGTHENING"

    def test_to_schema(self) -> None:
        analyzer = LongHorizonCivilizationPostureAnalyzer()
        schema = analyzer.to_schema({
            "posture_dimensions": ["d1", "d2"],
        })
        assert isinstance(schema, LongHorizonCivilizationPosture)
        assert schema.long_term_stability == 30.0


# ---------------------------------------------------------------------------
# Engine tests — singleton, thread-safety, assess
# ---------------------------------------------------------------------------

class TestMetaCommandEngine:
    """Tests for the singleton MetaCommandEngine."""

    def test_singleton_same_instance(self) -> None:
        MetaCommandEngine.reset_instance()
        e1 = MetaCommandEngine()
        e2 = MetaCommandEngine()
        assert e1 is e2

    def test_thread_safety(self) -> None:
        MetaCommandEngine.reset_instance()
        instances: list[MetaCommandEngine] = []

        def get_instance() -> None:
            instances.append(MetaCommandEngine())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        for inst in instances:
            assert inst is instances[0]

    def test_assess_with_empty_data(self) -> None:
        MetaCommandEngine.reset_instance()
        engine = MetaCommandEngine()
        report = engine.assess({})
        assert isinstance(report, MetaCommandReport)
        assert report.report_id.startswith("EMC-")
        assert isinstance(report.command_center, MetaCivilizationCommandCenter)
        assert isinstance(report.governance_atlas, TranscendentGovernanceAtlas)
        assert isinstance(report.coherence_heatmap, CivilizationCoherenceHeatmap)
        assert isinstance(report.immortality_topology, ConstitutionalImmortalityTopology)
        assert isinstance(report.transcendence_dashboard, EcosystemTranscendenceDashboard)
        assert isinstance(report.survivability_matrix, ExistentialSurvivabilityMatrix)
        assert isinstance(report.transcendence_readiness, AutonomousTranscendenceReadiness)
        assert isinstance(report.civilization_posture, LongHorizonCivilizationPosture)

    def test_assess_with_full_data(self) -> None:
        MetaCommandEngine.reset_instance()
        engine = MetaCommandEngine()
        report = engine.assess({
            "command_data": {
                "active_meta_regions": 8,
            },
            "atlas_data": {
                "mapped_meta_civilizations": 60,
                "transcendence_paths": ["p1", "p2", "p3", "p4", "p5"],
            },
            "coherence_data": {
                "high_coherence_zones": ["z1", "z2", "z3", "z4"],
            },
            "topology_data": {
                "immortality_nodes": ["n1", "n2", "n3", "n4", "n5", "n6"],
            },
            "dashboard_data": {
                "transcending_ecosystems": 9,
                "stagnant_ecosystems": 1,
            },
            "matrix_data": {
                "survivability_dimensions": ["d1", "d2", "d3", "d4"],
                "dimensional_scores": ["80.0", "90.0", "70.0", "85.0"],
            },
            "readiness_data": {
                "readiness_capabilities": ["c1", "c2", "c3", "c4", "c5", "c6"],
            },
            "posture_data": {
                "posture_dimensions": ["gov", "econ", "tech", "eco", "culture", "defense"],
            },
        })
        assert isinstance(report, MetaCommandReport)
        assert report.command_center is not None
        assert report.command_center.active_meta_regions == 8
        assert report.governance_atlas is not None
        assert report.governance_atlas.mapped_meta_civilizations == 60
        assert report.coherence_heatmap is not None
        assert len(report.coherence_heatmap.high_coherence_zones) == 4
        assert report.immortality_topology is not None
        assert len(report.immortality_topology.immortality_nodes) == 6
        assert report.transcendence_dashboard is not None
        assert report.transcendence_dashboard.transcending_ecosystems == 9
        assert report.survivability_matrix is not None
        assert report.survivability_matrix.overall_survivability == 81.25
        assert report.transcendence_readiness is not None
        assert report.transcendence_readiness.readiness_percentage == 60.0
        assert report.civilization_posture is not None
        assert report.civilization_posture.posture_trend == "STRENGTHENING"
        assert report.overall_meta_command_score > 0
        assert len(report.summary) > 0

    def test_assess_with_none_data(self) -> None:
        MetaCommandEngine.reset_instance()
        engine = MetaCommandEngine()
        report = engine.assess(None)
        assert isinstance(report, MetaCommandReport)
        assert report.overall_meta_command_score >= 0

    def test_prefix_value(self) -> None:
        assert PREFIX == "EMC"

    def test_hash_method(self) -> None:
        MetaCommandEngine.reset_instance()
        engine = MetaCommandEngine()
        hash_val = engine._hash_id("EMC-test-id")
        assert isinstance(hash_val, str)
        assert len(hash_val) == 16


# ---------------------------------------------------------------------------
# Reporter tests — json / markdown / html / grafana
# ---------------------------------------------------------------------------

class TestMetaCommandReporter:
    """Tests for the MetaCommandReporter export methods."""

    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        MetaCommandEngine.reset_instance()
        engine = MetaCommandEngine()
        self.report = engine.assess({
            "command_data": {"active_meta_regions": 6},
            "atlas_data": {
                "mapped_meta_civilizations": 40,
                "transcendence_paths": ["path-1", "path-2", "path-3"],
            },
            "coherence_data": {
                "high_coherence_zones": ["z1", "z2", "z3"],
                "low_coherence_zones": ["z4"],
            },
            "topology_data": {
                "immortality_nodes": ["n1", "n2", "n3", "n4"],
            },
            "dashboard_data": {
                "transcending_ecosystems": 7,
                "stagnant_ecosystems": 3,
            },
            "matrix_data": {
                "survivability_dimensions": ["env", "social", "tech"],
                "dimensional_scores": ["88.0", "72.0", "80.0"],
            },
            "readiness_data": {
                "readiness_capabilities": ["c1", "c2", "c3", "c4"],
            },
            "posture_data": {
                "posture_dimensions": ["gov", "econ", "tech"],
            },
        })
        self.reporter = MetaCommandReporter()

    def test_export_json(self) -> None:
        result = self.reporter.export_json(self.report)
        assert isinstance(result, str)
        data = json.loads(result)
        assert data["report_id"].startswith("EMC-")
        assert "command_center" in data
        assert "overall_meta_command_score" in data

    def test_export_markdown(self) -> None:
        result = self.reporter.export_markdown(self.report)
        assert isinstance(result, str)
        assert "# Meta-Command Report" in result
        assert self.report.report_id in result
        assert "## Summary" in result
        assert "## Command Center" in result
        assert "## Governance Atlas" in result
        assert "## Coherence Heatmap" in result
        assert "## Immortality Topology" in result
        assert "## Transcendence Dashboard" in result
        assert "## Survivability Matrix" in result
        assert "## Transcendence Readiness" in result
        assert "## Civilization Posture" in result

    def test_export_html(self) -> None:
        result = self.reporter.export_html(self.report)
        assert isinstance(result, str)
        assert "<!DOCTYPE html>" in result
        assert "<title>EMC Report" in result
        assert self.report.report_id in result

    def test_export_grafana_json(self) -> None:
        result = self.reporter.export_grafana_json(self.report)
        assert isinstance(result, str)
        data = json.loads(result)
        assert "dashboard" in data
        dashboard = data["dashboard"]
        assert dashboard["title"] == "EMC Meta-Command Dashboard"
        assert len(dashboard["panels"]) == 9
        assert dashboard["panels"][0]["title"] == "Overall Meta-Command Score"
        assert dashboard["panels"][0]["type"] == "gauge"
        assert dashboard["panels"][0]["max"] == 100

    def test_json_roundtrip(self) -> None:
        """Verify JSON roundtrip: export then re-parse."""
        result = self.reporter.export_json(self.report)
        data = json.loads(result)
        assert data["report_id"] == self.report.report_id
        assert "command_center" in data
