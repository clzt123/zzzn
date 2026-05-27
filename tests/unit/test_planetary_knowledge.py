from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import threading
from datetime import datetime
from pathlib import Path

import pytest

# Ensure the package is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from planetary.knowledge_continuum.schemas import (
    CrossCulturalKnowledgeBridge,
    FederatedSemanticEvolution,
    GlobalCausalGraph,
    GlobalKnowledgeContinuumSegment,
    KnowledgeDecayProjection,
    LongHorizonKnowledgeFidelity,
    MultilingualIndustrialKnowledgeFusion,
    PlanetaryKnowledgeReport,
)
from planetary.knowledge_continuum.continuum_segment import GlobalKnowledgeContinuumManager
from planetary.knowledge_continuum.semantic_evolution import FederatedSemanticEvolutionTracker
from planetary.knowledge_continuum.multilingual_fusion import MultilingualIndustrialKnowledgeFusionEngine
from planetary.knowledge_continuum.knowledge_fidelity import LongHorizonKnowledgeFidelityMonitor
from planetary.knowledge_continuum.global_causal import GlobalCausalGraphBuilder
from planetary.knowledge_continuum.cross_cultural import CrossCulturalKnowledgeBridgeEngine
from planetary.knowledge_continuum.knowledge_decay import KnowledgeDecayProjectionModeler
from planetary.knowledge_continuum.engine import PlanetaryKnowledgeEngine
from planetary.knowledge_continuum.reporter import PlanetaryKnowledgeReporter


# ============================================================
# Schema Tests (8 models + report)
# ============================================================


class TestGlobalKnowledgeContinuumSegmentSchema:
    """Tests for GlobalKnowledgeContinuumSegment Pydantic model."""

    def test_default_construction(self):
        model = GlobalKnowledgeContinuumSegment()
        assert model.segment_id.startswith("PKC-KS-")
        assert model.knowledge_domain == ""
        assert model.time_period_start == ""
        assert model.time_period_end == ""
        assert model.key_insights == []
        assert model.contributing_regions == []
        assert model.segment_coverage == 0.0
        assert model.predecessor_segment_id == ""
        assert model.successor_segment_id == ""
        assert model.segment_hash == ""

    def test_custom_values(self):
        model = GlobalKnowledgeContinuumSegment(
            knowledge_domain="industrial_manufacturing",
            time_period_start="2024-Q1",
            time_period_end="2024-Q4",
            key_insights=["automation_trends", "supply_chain_optimization"],
            contributing_regions=["NA", "EU", "APAC"],
            segment_coverage=0.75,
            predecessor_segment_id="PKC-KS-abc12345",
            segment_hash="abc123def456",
        )
        assert model.knowledge_domain == "industrial_manufacturing"
        assert model.time_period_start == "2024-Q1"
        assert model.time_period_end == "2024-Q4"
        assert model.key_insights == ["automation_trends", "supply_chain_optimization"]
        assert model.contributing_regions == ["NA", "EU", "APAC"]
        assert model.segment_coverage == 0.75
        assert model.predecessor_segment_id == "PKC-KS-abc12345"
        assert model.segment_hash == "abc123def456"

    def test_version_is_class_attribute(self):
        model = GlobalKnowledgeContinuumSegment()
        assert model.__version__ == "1.0.0"


class TestFederatedSemanticEvolutionSchema:
    """Tests for FederatedSemanticEvolution Pydantic model."""

    def test_default_construction(self):
        model = FederatedSemanticEvolution()
        assert model.evolution_id.startswith("PKC-FS-")
        assert model.semantic_domain == ""
        assert model.evolution_round == 0
        assert model.participating_federations == []
        assert model.semantic_drift_detected is False
        assert model.drift_magnitude == 0.0
        assert model.convergence_score == 0.0
        assert model.merged_ontology_version == ""
        assert model.evolution_hash == ""

    def test_custom_values(self):
        model = FederatedSemanticEvolution(
            semantic_domain="manufacturing_ontology",
            evolution_round=3,
            participating_federations=["FedA", "FedB"],
            semantic_drift_detected=True,
            drift_magnitude=0.15,
            convergence_score=0.82,
            merged_ontology_version="v2.1.0",
            evolution_hash="def789abc",
        )
        assert model.semantic_domain == "manufacturing_ontology"
        assert model.evolution_round == 3
        assert model.participating_federations == ["FedA", "FedB"]
        assert model.semantic_drift_detected is True
        assert model.drift_magnitude == 0.15
        assert model.convergence_score == 0.82
        assert model.merged_ontology_version == "v2.1.0"
        assert model.evolution_hash == "def789abc"

    def test_version(self):
        model = FederatedSemanticEvolution()
        assert model.__version__ == "1.0.0"


class TestMultilingualIndustrialKnowledgeFusionSchema:
    """Tests for MultilingualIndustrialKnowledgeFusion model."""

    def test_default_construction(self):
        model = MultilingualIndustrialKnowledgeFusion()
        assert model.fusion_id.startswith("PKC-MF-")
        assert model.source_languages == []
        assert model.target_language == ""
        assert model.knowledge_domains == []
        assert model.translation_accuracy == 0.0
        assert model.semantic_preservation_score == 0.0
        assert model.cross_lingual_entity_resolution == 0.0
        assert model.fused_knowledge_artifacts == []
        assert model.fusion_hash == ""

    def test_custom_values(self):
        model = MultilingualIndustrialKnowledgeFusion(
            source_languages=["en", "de", "ja"],
            target_language="zh",
            knowledge_domains=["manufacturing", "logistics"],
            translation_accuracy=0.95,
            semantic_preservation_score=0.88,
            cross_lingual_entity_resolution=0.82,
            fused_knowledge_artifacts=["art1", "art2", "art3"],
            fusion_hash="ghi123",
        )
        assert model.source_languages == ["en", "de", "ja"]
        assert model.target_language == "zh"
        assert model.knowledge_domains == ["manufacturing", "logistics"]
        assert model.translation_accuracy == 0.95
        assert model.semantic_preservation_score == 0.88
        assert model.cross_lingual_entity_resolution == 0.82
        assert len(model.fused_knowledge_artifacts) == 3

    def test_version(self):
        model = MultilingualIndustrialKnowledgeFusion()
        assert model.__version__ == "1.0.0"


class TestLongHorizonKnowledgeFidelitySchema:
    """Tests for LongHorizonKnowledgeFidelity model."""

    def test_default_construction(self):
        model = LongHorizonKnowledgeFidelity()
        assert model.fidelity_id.startswith("PKC-KF-")
        assert model.knowledge_origin_date == ""
        assert model.fidelity_score == 0.0
        assert model.information_loss_rate == 0.0
        assert model.preservation_method == ""
        assert model.verification_sources == []
        assert model.transmission_generations == 0
        assert model.corruption_detected is False
        assert model.fidelity_hash == ""

    def test_custom_values(self):
        model = LongHorizonKnowledgeFidelity(
            knowledge_origin_date="1950-01-01",
            fidelity_score=0.92,
            information_loss_rate=0.05,
            preservation_method="digital_archival",
            verification_sources=["source1", "source2"],
            transmission_generations=5,
            corruption_detected=False,
            fidelity_hash="fid123",
        )
        assert model.knowledge_origin_date == "1950-01-01"
        assert model.fidelity_score == 0.92
        assert model.information_loss_rate == 0.05
        assert model.preservation_method == "digital_archival"
        assert model.transmission_generations == 5
        assert model.corruption_detected is False

    def test_version(self):
        model = LongHorizonKnowledgeFidelity()
        assert model.__version__ == "1.0.0"


class TestGlobalCausalGraphSchema:
    """Tests for GlobalCausalGraph model."""

    def test_default_construction(self):
        model = GlobalCausalGraph()
        assert model.graph_id.startswith("PKC-GC-")
        assert model.root_cause_nodes == []
        assert model.effect_nodes == []
        assert model.causal_edges_count == 0
        assert model.causal_strength_mean == 0.0
        assert model.confounding_factors == []
        assert model.graph_completeness == 0.0
        assert model.verified_edges_pct == 0.0
        assert model.graph_hash == ""

    def test_custom_values(self):
        model = GlobalCausalGraph(
            root_cause_nodes=["supply_shortage", "labor_strike"],
            effect_nodes=["production_delay", "cost_increase"],
            causal_edges_count=4,
            causal_strength_mean=0.73,
            confounding_factors=["market_volatility"],
            graph_completeness=0.85,
            verified_edges_pct=0.60,
            graph_hash="gph456",
        )
        assert model.root_cause_nodes == ["supply_shortage", "labor_strike"]
        assert model.effect_nodes == ["production_delay", "cost_increase"]
        assert model.causal_edges_count == 4
        assert model.causal_strength_mean == 0.73
        assert model.graph_completeness == 0.85
        assert model.verified_edges_pct == 0.60

    def test_version(self):
        model = GlobalCausalGraph()
        assert model.__version__ == "1.0.0"


class TestCrossCulturalKnowledgeBridgeSchema:
    """Tests for CrossCulturalKnowledgeBridge model."""

    def test_default_construction(self):
        model = CrossCulturalKnowledgeBridge()
        assert model.bridge_id.startswith("PKC-CB-")
        assert model.culture_a == ""
        assert model.culture_b == ""
        assert model.shared_concepts == []
        assert model.translation_equivalence_score == 0.0
        assert model.cultural_context_preservation == 0.0
        assert model.bridging_artifacts_count == 0
        assert model.knowledge_transfer_success_rate == 0.0
        assert model.bridge_hash == ""

    def test_custom_values(self):
        model = CrossCulturalKnowledgeBridge(
            culture_a="Western_industrial",
            culture_b="East_Asian_manufacturing",
            shared_concepts=["kaizen", "lean_manufacturing"],
            translation_equivalence_score=0.78,
            cultural_context_preservation=0.82,
            bridging_artifacts_count=12,
            knowledge_transfer_success_rate=0.74,
            bridge_hash="brg789",
        )
        assert model.culture_a == "Western_industrial"
        assert model.culture_b == "East_Asian_manufacturing"
        assert model.shared_concepts == ["kaizen", "lean_manufacturing"]
        assert model.translation_equivalence_score == 0.78
        assert model.cultural_context_preservation == 0.82
        assert model.bridging_artifacts_count == 12
        assert model.knowledge_transfer_success_rate == 0.74

    def test_version(self):
        model = CrossCulturalKnowledgeBridge()
        assert model.__version__ == "1.0.0"


class TestKnowledgeDecayProjectionSchema:
    """Tests for KnowledgeDecayProjection model."""

    def test_default_construction(self):
        model = KnowledgeDecayProjection()
        assert model.projection_id.startswith("PKC-KD-")
        assert model.knowledge_asset == ""
        assert model.current_retention_rate == 0.0
        assert model.projected_half_life_years == 0
        assert model.decay_factors == []
        assert model.refresh_mechanisms == []
        assert model.criticality_score == 0.0
        assert model.preservation_urgency == 0.0
        assert model.projection_hash == ""

    def test_custom_values(self):
        model = KnowledgeDecayProjection(
            knowledge_asset="lean_manufacturing_principles",
            current_retention_rate=0.85,
            projected_half_life_years=15,
            decay_factors=["tech_obsolescence", "workforce_turnover"],
            refresh_mechanisms=["quarterly_training", "digital_knowledge_base"],
            criticality_score=0.90,
            preservation_urgency=0.65,
            projection_hash="dec456",
        )
        assert model.knowledge_asset == "lean_manufacturing_principles"
        assert model.current_retention_rate == 0.85
        assert model.projected_half_life_years == 15
        assert len(model.decay_factors) == 2
        assert len(model.refresh_mechanisms) == 2
        assert model.criticality_score == 0.90
        assert model.preservation_urgency == 0.65

    def test_version(self):
        model = KnowledgeDecayProjection()
        assert model.__version__ == "1.0.0"


class TestPlanetaryKnowledgeReportSchema:
    """Tests for PlanetaryKnowledgeReport model."""

    def test_default_construction(self):
        report = PlanetaryKnowledgeReport()
        assert report.report_id == ""
        assert report.continuum_segment is None
        assert report.semantic_evolution is None
        assert report.multilingual_fusion is None
        assert report.knowledge_fidelity is None
        assert report.global_causal is None
        assert report.cross_cultural is None
        assert report.knowledge_decay is None
        assert report.overall_planetary_knowledge_score == 0.0
        assert report.summary == ""
        assert report.generated_at is not None

    def test_with_sub_models(self):
        now = datetime.utcnow()
        cs = GlobalKnowledgeContinuumSegment(
            knowledge_domain="industry_4",
            segment_coverage=0.80,
        )
        se = FederatedSemanticEvolution(
            semantic_domain="manufacturing",
            convergence_score=0.75,
        )
        report = PlanetaryKnowledgeReport(
            report_id="PKC-test-001",
            generated_at=now,
            continuum_segment=cs,
            semantic_evolution=se,
            overall_planetary_knowledge_score=0.775,
            summary="Test report",
        )
        assert report.report_id == "PKC-test-001"
        assert report.continuum_segment is not None
        assert report.continuum_segment.knowledge_domain == "industry_4"
        assert report.semantic_evolution is not None
        assert report.semantic_evolution.convergence_score == 0.75
        assert report.overall_planetary_knowledge_score == 0.775
        assert report.summary == "Test report"

    def test_version(self):
        report = PlanetaryKnowledgeReport()
        assert report.__version__ == "1.0.0"


# ============================================================
# Component Tests - GlobalKnowledgeContinuumManager
# ============================================================


class TestGlobalKnowledgeContinuumManagerComponent:
    """Tests for GlobalKnowledgeContinuumManager component."""

    def test_run_none_data(self):
        mgr = GlobalKnowledgeContinuumManager()
        result = mgr.run()
        assert result["knowledge_domain"] == ""
        assert result["time_period_start"] == ""
        assert result["time_period_end"] == ""
        assert result["key_insights"] == []
        assert result["contributing_regions"] == []
        assert result["segment_coverage"] == 0.0
        assert result["predecessor_segment_id"] == ""
        assert result["successor_segment_id"] == ""
        assert len(result["segment_hash"]) == 64

    def test_run_with_data(self):
        data = {
            "knowledge_domain": "emerging_tech",
            "time_period_start": "2025-01",
            "time_period_end": "2025-06",
            "key_insights": ["ai_disruption", "robotics_advance"],
            "contributing_regions": ["NA", "EU"],
            "segment_coverage": 0.65,
            "predecessor_segment_id": "PKC-KS-old123",
        }
        mgr = GlobalKnowledgeContinuumManager(data)
        result = mgr.run()
        assert result["knowledge_domain"] == "emerging_tech"
        assert result["time_period_start"] == "2025-01"
        assert result["time_period_end"] == "2025-06"
        assert len(result["key_insights"]) == 2
        assert len(result["contributing_regions"]) == 2
        assert result["segment_coverage"] == 0.65
        assert result["predecessor_segment_id"] == "PKC-KS-old123"
        assert len(result["segment_hash"]) == 64

    def test_clamping_coverage_above_one(self):
        mgr = GlobalKnowledgeContinuumManager({"segment_coverage": 1.5})
        result = mgr.run()
        assert result["segment_coverage"] == 1.0

    def test_clamping_coverage_below_zero(self):
        mgr = GlobalKnowledgeContinuumManager({"segment_coverage": -0.3})
        result = mgr.run()
        assert result["segment_coverage"] == 0.0

    def test_hash_deterministic(self):
        data = {
            "knowledge_domain": "test_domain",
            "key_insights": ["insight1"],
            "contributing_regions": ["region1"],
            "segment_coverage": 0.5,
        }
        mgr1 = GlobalKnowledgeContinuumManager(data)
        mgr2 = GlobalKnowledgeContinuumManager(data)
        assert mgr1.run()["segment_hash"] == mgr2.run()["segment_hash"]

    def test_hash_is_sha256(self):
        data = {
            "knowledge_domain": "dom",
            "time_period_start": "2024",
            "time_period_end": "2025",
            "key_insights": ["i1"],
            "contributing_regions": ["r1"],
            "segment_coverage": 0.5,
        }
        mgr = GlobalKnowledgeContinuumManager(data)
        result = mgr.run()
        expected_content = "dom|2024|2025|i1|r1|0.5000"
        expected = hashlib.sha256(expected_content.encode("utf-8")).hexdigest()
        assert result["segment_hash"] == expected

    def test_to_schema(self):
        mgr = GlobalKnowledgeContinuumManager({
            "knowledge_domain": "test",
            "segment_coverage": 0.8,
        })
        result = mgr.run()
        schema = mgr.to_schema(result)
        assert isinstance(schema, GlobalKnowledgeContinuumSegment)
        assert schema.knowledge_domain == "test"
        assert schema.segment_coverage == 0.8
        assert len(schema.segment_hash) == 64


# ============================================================
# Component Tests - FederatedSemanticEvolutionTracker
# ============================================================


class TestFederatedSemanticEvolutionTrackerComponent:
    """Tests for FederatedSemanticEvolutionTracker component."""

    def test_run_none_data(self):
        tracker = FederatedSemanticEvolutionTracker()
        result = tracker.run()
        assert result["semantic_domain"] == ""
        assert result["evolution_round"] == 0
        assert result["participating_federations"] == []
        assert result["semantic_drift_detected"] is False
        assert result["drift_magnitude"] == 0.0
        assert result["convergence_score"] == 0.0
        assert result["merged_ontology_version"] == ""
        assert len(result["evolution_hash"]) == 64

    def test_run_with_data(self):
        data = {
            "semantic_domain": "industrial_ontology",
            "evolution_round": 5,
            "participating_federations": ["F1", "F2", "F3"],
            "semantic_drift_detected": True,
            "drift_magnitude": 0.25,
            "convergence_score": 0.78,
            "merged_ontology_version": "v3.0",
        }
        tracker = FederatedSemanticEvolutionTracker(data)
        result = tracker.run()
        assert result["semantic_domain"] == "industrial_ontology"
        assert result["evolution_round"] == 5
        assert len(result["participating_federations"]) == 3
        assert result["semantic_drift_detected"] is True
        assert result["drift_magnitude"] == 0.25
        assert result["convergence_score"] == 0.78
        assert result["merged_ontology_version"] == "v3.0"

    def test_clamping_drift_magnitude(self):
        tracker = FederatedSemanticEvolutionTracker({"drift_magnitude": 2.0})
        result = tracker.run()
        assert result["drift_magnitude"] == 1.0

    def test_clamping_convergence_score(self):
        tracker = FederatedSemanticEvolutionTracker({"convergence_score": -0.5})
        result = tracker.run()
        assert result["convergence_score"] == 0.0

    def test_hash_deterministic(self):
        data = {
            "semantic_domain": "test_ontology",
            "evolution_round": 2,
            "participating_federations": ["FedX"],
            "semantic_drift_detected": False,
            "drift_magnitude": 0.1,
            "convergence_score": 0.7,
            "merged_ontology_version": "v1.0",
        }
        t1 = FederatedSemanticEvolutionTracker(data)
        t2 = FederatedSemanticEvolutionTracker(data)
        assert t1.run()["evolution_hash"] == t2.run()["evolution_hash"]

    def test_to_schema(self):
        tracker = FederatedSemanticEvolutionTracker({
            "semantic_domain": "ont",
            "evolution_round": 1,
            "convergence_score": 0.6,
        })
        result = tracker.run()
        schema = tracker.to_schema(result)
        assert isinstance(schema, FederatedSemanticEvolution)
        assert schema.semantic_domain == "ont"
        assert schema.convergence_score == 0.6


# ============================================================
# Component Tests - MultilingualIndustrialKnowledgeFusionEngine
# ============================================================


class TestMultilingualIndustrialKnowledgeFusionEngineComponent:
    """Tests for MultilingualIndustrialKnowledgeFusionEngine."""

    def test_run_none_data(self):
        engine = MultilingualIndustrialKnowledgeFusionEngine()
        result = engine.run()
        assert result["source_languages"] == []
        assert result["target_language"] == ""
        assert result["knowledge_domains"] == []
        assert result["translation_accuracy"] == 0.0
        assert result["semantic_preservation_score"] == 0.0
        assert result["cross_lingual_entity_resolution"] == 0.0
        assert result["fused_knowledge_artifacts"] == []
        assert len(result["fusion_hash"]) == 64

    def test_run_with_data(self):
        data = {
            "source_languages": ["en", "fr", "de"],
            "target_language": "es",
            "knowledge_domains": ["engineering", "quality"],
            "translation_accuracy": 0.94,
            "semantic_preservation_score": 0.89,
            "cross_lingual_entity_resolution": 0.81,
            "fused_knowledge_artifacts": ["art1", "art2"],
        }
        engine = MultilingualIndustrialKnowledgeFusionEngine(data)
        result = engine.run()
        assert result["source_languages"] == ["en", "fr", "de"]
        assert result["target_language"] == "es"
        assert result["translation_accuracy"] == 0.94
        assert result["semantic_preservation_score"] == 0.89
        assert result["cross_lingual_entity_resolution"] == 0.81
        assert len(result["fused_knowledge_artifacts"]) == 2

    def test_clamping_accuracy_above_one(self):
        engine = MultilingualIndustrialKnowledgeFusionEngine({"translation_accuracy": 1.5})
        result = engine.run()
        assert result["translation_accuracy"] == 1.0

    def test_hash_deterministic(self):
        data = {
            "source_languages": ["en", "de"],
            "target_language": "fr",
            "knowledge_domains": ["eng"],
            "translation_accuracy": 0.9,
            "semantic_preservation_score": 0.85,
            "cross_lingual_entity_resolution": 0.8,
            "fused_knowledge_artifacts": ["a1"],
        }
        e1 = MultilingualIndustrialKnowledgeFusionEngine(data)
        e2 = MultilingualIndustrialKnowledgeFusionEngine(data)
        assert e1.run()["fusion_hash"] == e2.run()["fusion_hash"]

    def test_to_schema(self):
        engine = MultilingualIndustrialKnowledgeFusionEngine({
            "source_languages": ["en"],
            "target_language": "zh",
            "semantic_preservation_score": 0.88,
        })
        result = engine.run()
        schema = engine.to_schema(result)
        assert isinstance(schema, MultilingualIndustrialKnowledgeFusion)
        assert schema.target_language == "zh"
        assert schema.semantic_preservation_score == 0.88


# ============================================================
# Component Tests - LongHorizonKnowledgeFidelityMonitor
# ============================================================


class TestLongHorizonKnowledgeFidelityMonitorComponent:
    """Tests for LongHorizonKnowledgeFidelityMonitor."""

    def test_run_none_data(self):
        monitor = LongHorizonKnowledgeFidelityMonitor()
        result = monitor.run()
        assert result["knowledge_origin_date"] == ""
        assert result["fidelity_score"] == 0.0
        assert result["information_loss_rate"] == 0.0
        assert result["preservation_method"] == ""
        assert result["verification_sources"] == []
        assert result["transmission_generations"] == 0
        assert result["corruption_detected"] is False
        assert len(result["fidelity_hash"]) == 64

    def test_run_with_data(self):
        data = {
            "knowledge_origin_date": "2000-01-01",
            "fidelity_score": 0.91,
            "information_loss_rate": 0.04,
            "preservation_method": "blockchain_archive",
            "verification_sources": ["v1", "v2", "v3"],
            "transmission_generations": 7,
            "corruption_detected": False,
        }
        monitor = LongHorizonKnowledgeFidelityMonitor(data)
        result = monitor.run()
        assert result["knowledge_origin_date"] == "2000-01-01"
        assert result["fidelity_score"] == 0.91
        assert result["information_loss_rate"] == 0.04
        assert result["preservation_method"] == "blockchain_archive"
        assert len(result["verification_sources"]) == 3
        assert result["transmission_generations"] == 7
        assert result["corruption_detected"] is False

    def test_clamping_fidelity(self):
        monitor = LongHorizonKnowledgeFidelityMonitor({"fidelity_score": 2.0})
        result = monitor.run()
        assert result["fidelity_score"] == 1.0

    def test_hash_deterministic(self):
        data = {
            "knowledge_origin_date": "2010-01-01",
            "fidelity_score": 0.8,
            "information_loss_rate": 0.1,
            "preservation_method": "digital",
            "verification_sources": ["src1"],
            "transmission_generations": 3,
            "corruption_detected": False,
        }
        m1 = LongHorizonKnowledgeFidelityMonitor(data)
        m2 = LongHorizonKnowledgeFidelityMonitor(data)
        assert m1.run()["fidelity_hash"] == m2.run()["fidelity_hash"]

    def test_to_schema(self):
        monitor = LongHorizonKnowledgeFidelityMonitor({
            "knowledge_origin_date": "2020-01-01",
            "fidelity_score": 0.95,
            "transmission_generations": 2,
        })
        result = monitor.run()
        schema = monitor.to_schema(result)
        assert isinstance(schema, LongHorizonKnowledgeFidelity)
        assert schema.fidelity_score == 0.95
        assert schema.transmission_generations == 2


# ============================================================
# Component Tests - GlobalCausalGraphBuilder
# ============================================================


class TestGlobalCausalGraphBuilderComponent:
    """Tests for GlobalCausalGraphBuilder."""

    def test_run_none_data(self):
        builder = GlobalCausalGraphBuilder()
        result = builder.run()
        assert result["root_cause_nodes"] == []
        assert result["effect_nodes"] == []
        assert result["causal_edges_count"] == 0
        assert result["causal_strength_mean"] == 0.0
        assert result["confounding_factors"] == []
        assert result["graph_completeness"] == 0.0
        assert result["verified_edges_pct"] == 0.0
        assert len(result["graph_hash"]) == 64

    def test_run_with_data(self):
        data = {
            "root_cause_nodes": ["r1", "r2"],
            "effect_nodes": ["e1", "e2", "e3"],
            "causal_edges_count": 6,
            "causal_strength_mean": 0.72,
            "confounding_factors": ["c1"],
            "graph_completeness": 0.83,
            "verified_edges_pct": 0.60,
        }
        builder = GlobalCausalGraphBuilder(data)
        result = builder.run()
        assert len(result["root_cause_nodes"]) == 2
        assert len(result["effect_nodes"]) == 3
        assert result["causal_edges_count"] == 6
        assert result["causal_strength_mean"] == 0.72
        assert result["graph_completeness"] == 0.83
        assert result["verified_edges_pct"] == 0.60

    def test_clamping_strength(self):
        builder = GlobalCausalGraphBuilder({"causal_strength_mean": 3.0})
        result = builder.run()
        assert result["causal_strength_mean"] == 1.0

    def test_clamping_completeness_negative(self):
        builder = GlobalCausalGraphBuilder({"graph_completeness": -1.0})
        result = builder.run()
        assert result["graph_completeness"] == 0.0

    def test_hash_deterministic(self):
        data = {
            "root_cause_nodes": ["rc1"],
            "effect_nodes": ["ef1"],
            "causal_edges_count": 1,
        }
        b1 = GlobalCausalGraphBuilder(data)
        b2 = GlobalCausalGraphBuilder(data)
        assert b1.run()["graph_hash"] == b2.run()["graph_hash"]

    def test_to_schema(self):
        builder = GlobalCausalGraphBuilder({
            "root_cause_nodes": ["rc1"],
            "effect_nodes": ["ef1", "ef2"],
            "causal_edges_count": 2,
            "graph_completeness": 0.7,
        })
        result = builder.run()
        schema = builder.to_schema(result)
        assert isinstance(schema, GlobalCausalGraph)
        assert schema.causal_edges_count == 2
        assert schema.graph_completeness == 0.7


# ============================================================
# Component Tests - CrossCulturalKnowledgeBridgeEngine
# ============================================================


class TestCrossCulturalKnowledgeBridgeEngineComponent:
    """Tests for CrossCulturalKnowledgeBridgeEngine."""

    def test_run_none_data(self):
        engine = CrossCulturalKnowledgeBridgeEngine()
        result = engine.run()
        assert result["culture_a"] == ""
        assert result["culture_b"] == ""
        assert result["shared_concepts"] == []
        assert result["translation_equivalence_score"] == 0.0
        assert result["cultural_context_preservation"] == 0.0
        assert result["bridging_artifacts_count"] == 0
        assert result["knowledge_transfer_success_rate"] == 0.0
        assert len(result["bridge_hash"]) == 64

    def test_run_with_data(self):
        data = {
            "culture_a": "Western",
            "culture_b": "Eastern",
            "shared_concepts": ["safety_standards", "quality_metrics"],
            "translation_equivalence_score": 0.81,
            "cultural_context_preservation": 0.79,
            "bridging_artifacts_count": 15,
            "knowledge_transfer_success_rate": 0.76,
        }
        engine = CrossCulturalKnowledgeBridgeEngine(data)
        result = engine.run()
        assert result["culture_a"] == "Western"
        assert result["culture_b"] == "Eastern"
        assert len(result["shared_concepts"]) == 2
        assert result["translation_equivalence_score"] == 0.81
        assert result["cultural_context_preservation"] == 0.79
        assert result["bridging_artifacts_count"] == 15
        assert result["knowledge_transfer_success_rate"] == 0.76

    def test_clamping_equivalence(self):
        engine = CrossCulturalKnowledgeBridgeEngine({"translation_equivalence_score": -0.5})
        result = engine.run()
        assert result["translation_equivalence_score"] == 0.0

    def test_hash_deterministic(self):
        data = {
            "culture_a": "A",
            "culture_b": "B",
            "shared_concepts": ["c1"],
            "translation_equivalence_score": 0.5,
        }
        e1 = CrossCulturalKnowledgeBridgeEngine(data)
        e2 = CrossCulturalKnowledgeBridgeEngine(data)
        assert e1.run()["bridge_hash"] == e2.run()["bridge_hash"]

    def test_to_schema(self):
        engine = CrossCulturalKnowledgeBridgeEngine({
            "culture_a": "West",
            "culture_b": "East",
            "translation_equivalence_score": 0.7,
        })
        result = engine.run()
        schema = engine.to_schema(result)
        assert isinstance(schema, CrossCulturalKnowledgeBridge)
        assert schema.culture_a == "West"
        assert schema.translation_equivalence_score == 0.7


# ============================================================
# Component Tests - KnowledgeDecayProjectionModeler
# ============================================================


class TestKnowledgeDecayProjectionModelerComponent:
    """Tests for KnowledgeDecayProjectionModeler."""

    def test_run_none_data(self):
        modeler = KnowledgeDecayProjectionModeler()
        result = modeler.run()
        assert result["knowledge_asset"] == ""
        assert result["current_retention_rate"] == 0.0
        assert result["projected_half_life_years"] == 0
        assert result["decay_factors"] == []
        assert result["refresh_mechanisms"] == []
        assert result["criticality_score"] == 0.0
        assert result["preservation_urgency"] == 0.0
        assert len(result["projection_hash"]) == 64

    def test_run_with_data(self):
        data = {
            "knowledge_asset": "tacit_manufacturing_knowledge",
            "current_retention_rate": 0.72,
            "projected_half_life_years": 10,
            "decay_factors": ["retirement", "automation"],
            "refresh_mechanisms": ["mentoring", "documentation"],
            "criticality_score": 0.88,
            "preservation_urgency": 0.74,
        }
        modeler = KnowledgeDecayProjectionModeler(data)
        result = modeler.run()
        assert result["knowledge_asset"] == "tacit_manufacturing_knowledge"
        assert result["current_retention_rate"] == 0.72
        assert result["projected_half_life_years"] == 10
        assert len(result["decay_factors"]) == 2
        assert len(result["refresh_mechanisms"]) == 2
        assert result["criticality_score"] == 0.88
        assert result["preservation_urgency"] == 0.74

    def test_clamping_criticality(self):
        modeler = KnowledgeDecayProjectionModeler({"criticality_score": 2.5})
        result = modeler.run()
        assert result["criticality_score"] == 1.0

    def test_clamping_urgency_negative(self):
        modeler = KnowledgeDecayProjectionModeler({"preservation_urgency": -0.5})
        result = modeler.run()
        assert result["preservation_urgency"] == 0.0

    def test_hash_deterministic(self):
        data = {
            "knowledge_asset": "test_asset",
            "current_retention_rate": 0.5,
            "projected_half_life_years": 5,
            "decay_factors": ["f1"],
            "refresh_mechanisms": ["rm1"],
            "criticality_score": 0.7,
            "preservation_urgency": 0.6,
        }
        m1 = KnowledgeDecayProjectionModeler(data)
        m2 = KnowledgeDecayProjectionModeler(data)
        assert m1.run()["projection_hash"] == m2.run()["projection_hash"]

    def test_to_schema(self):
        modeler = KnowledgeDecayProjectionModeler({
            "knowledge_asset": "critical_knowledge",
            "current_retention_rate": 0.9,
            "criticality_score": 0.95,
        })
        result = modeler.run()
        schema = modeler.to_schema(result)
        assert isinstance(schema, KnowledgeDecayProjection)
        assert schema.knowledge_asset == "critical_knowledge"
        assert schema.current_retention_rate == 0.9


# ============================================================
# Engine Tests
# ============================================================


class TestPlanetaryKnowledgeEngine:
    """Tests for PlanetaryKnowledgeEngine singleton."""

    def test_singleton_same_instance(self):
        PlanetaryKnowledgeEngine.reset_instance()
        e1 = PlanetaryKnowledgeEngine.get_instance()
        e2 = PlanetaryKnowledgeEngine.get_instance()
        assert e1 is e2

    def test_get_instance(self):
        PlanetaryKnowledgeEngine.reset_instance()
        e1 = PlanetaryKnowledgeEngine.get_instance()
        e2 = PlanetaryKnowledgeEngine.get_instance()
        assert e1 is e2

    def test_thread_safety(self):
        PlanetaryKnowledgeEngine.reset_instance()
        instances: list[PlanetaryKnowledgeEngine] = []

        def get_instance():
            instances.append(PlanetaryKnowledgeEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert all(inst is instances[0] for inst in instances)

    def test_assess_empty_data(self):
        PlanetaryKnowledgeEngine.reset_instance()
        engine = PlanetaryKnowledgeEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, PlanetaryKnowledgeReport)
        assert report.report_id.startswith("PKC-")
        assert report.continuum_segment is not None
        assert report.semantic_evolution is not None
        assert report.multilingual_fusion is not None
        assert report.knowledge_fidelity is not None
        assert report.global_causal is not None
        assert report.cross_cultural is not None
        assert report.knowledge_decay is not None
        assert report.overall_planetary_knowledge_score >= 0.0
        assert report.summary != ""

    def test_assess_full_data(self):
        PlanetaryKnowledgeEngine.reset_instance()
        engine = PlanetaryKnowledgeEngine.get_instance()
        data = {
            "continuum": {
                "knowledge_domain": "advanced_manufacturing",
                "key_insights": ["industry_4.0", "smart_factory"],
                "contributing_regions": ["NA", "EU", "APAC"],
                "segment_coverage": 0.85,
            },
            "semantic": {
                "semantic_domain": "manufacturing_ontology",
                "evolution_round": 4,
                "participating_federations": ["FedA", "FedB", "FedC"],
                "convergence_score": 0.78,
            },
            "multilingual": {
                "source_languages": ["en", "de", "ja"],
                "target_language": "zh",
                "knowledge_domains": ["manufacturing"],
                "translation_accuracy": 0.92,
                "semantic_preservation_score": 0.87,
                "cross_lingual_entity_resolution": 0.83,
            },
            "fidelity": {
                "knowledge_origin_date": "1990-01-01",
                "fidelity_score": 0.89,
                "information_loss_rate": 0.06,
                "preservation_method": "triple_redundant_archive",
                "transmission_generations": 4,
            },
            "causal": {
                "root_cause_nodes": ["material_shortage"],
                "effect_nodes": ["production_delay"],
                "causal_edges_count": 5,
                "causal_strength_mean": 0.71,
                "graph_completeness": 0.79,
                "verified_edges_pct": 0.55,
            },
            "cross_cultural": {
                "culture_a": "Western_industrial",
                "culture_b": "East_Asian_manufacturing",
                "shared_concepts": ["six_sigma", "lean"],
                "translation_equivalence_score": 0.77,
                "cultural_context_preservation": 0.81,
                "bridging_artifacts_count": 10,
                "knowledge_transfer_success_rate": 0.73,
            },
            "decay": {
                "knowledge_asset": "tacit_expertise",
                "current_retention_rate": 0.68,
                "projected_half_life_years": 8,
                "decay_factors": ["retirement"],
                "refresh_mechanisms": ["training"],
                "criticality_score": 0.94,
                "preservation_urgency": 0.72,
            },
        }
        report = engine.assess(data)
        assert report.report_id.startswith("PKC-")
        assert report.continuum_segment is not None
        assert report.continuum_segment.segment_coverage == 0.85
        assert report.semantic_evolution is not None
        assert report.semantic_evolution.convergence_score == 0.78
        assert report.multilingual_fusion is not None
        assert report.multilingual_fusion.semantic_preservation_score == 0.87
        assert report.knowledge_fidelity is not None
        assert report.knowledge_fidelity.fidelity_score == 0.89
        assert report.global_causal is not None
        assert report.global_causal.graph_completeness == 0.79
        assert report.cross_cultural is not None
        assert report.cross_cultural.translation_equivalence_score == 0.77
        assert report.knowledge_decay is not None
        assert report.knowledge_decay.current_retention_rate == 0.68
        assert report.overall_planetary_knowledge_score > 0.0
        assert report.summary != ""

    def test_reset_instance(self):
        PlanetaryKnowledgeEngine.reset_instance()
        e1 = PlanetaryKnowledgeEngine.get_instance()
        PlanetaryKnowledgeEngine.reset_instance()
        e2 = PlanetaryKnowledgeEngine.get_instance()
        assert e1 is not e2

    def test_report_id_format(self):
        PlanetaryKnowledgeEngine.reset_instance()
        engine = PlanetaryKnowledgeEngine.get_instance()
        report = engine.assess()
        # Format: PKC-YYYYMMDD-HHMMSS-xxxxxxxx
        assert report.report_id.startswith("PKC-")
        parts = report.report_id.split("-")
        assert len(parts) == 4
        assert parts[0] == "PKC"
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # hex


# ============================================================
# Reporter Tests
# ============================================================


class TestPlanetaryKnowledgeReporter:
    """Tests for PlanetaryKnowledgeReporter."""

    @staticmethod
    def _make_report() -> PlanetaryKnowledgeReport:
        PlanetaryKnowledgeEngine.reset_instance()
        engine = PlanetaryKnowledgeEngine.get_instance()
        data = {
            "continuum": {
                "knowledge_domain": "test_domain",
                "segment_coverage": 0.85,
            },
            "semantic": {
                "semantic_domain": "test_ontology",
                "participating_federations": ["F1"],
                "evolution_round": 2,
                "convergence_score": 0.78,
            },
            "multilingual": {
                "source_languages": ["en", "de"],
                "target_language": "fr",
                "semantic_preservation_score": 0.87,
            },
            "fidelity": {
                "fidelity_score": 0.89,
                "transmission_generations": 3,
            },
            "causal": {
                "root_cause_nodes": ["rc1"],
                "effect_nodes": ["ef1"],
                "causal_edges_count": 2,
                "graph_completeness": 0.79,
            },
            "cross_cultural": {
                "culture_a": "West",
                "culture_b": "East",
                "translation_equivalence_score": 0.77,
            },
            "decay": {
                "knowledge_asset": "test_knowledge",
                "current_retention_rate": 0.68,
            },
        }
        return engine.assess(data)

    def test_export_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PlanetaryKnowledgeReporter(output_dir=tmpdir)
            report = self._make_report()
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"].startswith("PKC-")
            assert "overall_planetary_knowledge_score" in data

    def test_export_markdown(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PlanetaryKnowledgeReporter(output_dir=tmpdir)
            report = self._make_report()
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "# Planetary Knowledge Continuum Report" in content
            assert "Overall Planetary Knowledge Score" in content

    def test_export_html(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PlanetaryKnowledgeReporter(output_dir=tmpdir)
            report = self._make_report()
            path = reporter.export_html(report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Overall Planetary Knowledge Score" in content

    def test_export_grafana(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PlanetaryKnowledgeReporter(output_dir=tmpdir)
            report = self._make_report()
            path = reporter.export_grafana(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
            assert data["dashboard"]["title"] == "Planetary Knowledge Continuum Dashboard"
            assert len(data["dashboard"]["panels"]) >= 1

    def test_creates_output_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = os.path.join(tmpdir, "nested", "reports")
            reporter = PlanetaryKnowledgeReporter(output_dir=out_dir)
            report = self._make_report()
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert os.path.isdir(out_dir)

    def test_custom_filenames(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PlanetaryKnowledgeReporter(output_dir=tmpdir)
            report = self._make_report()
            json_path = reporter.export_json(report, "custom.json")
            md_path = reporter.export_markdown(report, "custom.md")
            html_path = reporter.export_html(report, "custom.html")
            grafana_path = reporter.export_grafana(report, "custom_grafana.json")
            assert os.path.basename(json_path) == "custom.json"
            assert os.path.basename(md_path) == "custom.md"
            assert os.path.basename(html_path) == "custom.html"
            assert os.path.basename(grafana_path) == "custom_grafana.json"
