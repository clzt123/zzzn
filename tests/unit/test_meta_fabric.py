"""CMF unit tests — ~30 tests covering schemas, components, engine, and reporter."""
from __future__ import annotations

import json
import re
import uuid

import pytest

from cognition.meta_fabric.autonomous_adaptation import AutonomousCognitionAdapter
from cognition.meta_fabric.engine import MetaFabricEngine
from cognition.meta_fabric.intelligence_lineage import IntelligenceLineagePropagator
from cognition.meta_fabric.long_horizon_cognition import LongHorizonCognitionEngine
from cognition.meta_fabric.meta_cognition import MetaCognitionGraphBuilder
from cognition.meta_fabric.multi_domain_synthesis import MultiDomainSynthesisEngine
from cognition.meta_fabric.recursive_reasoning import RecursiveReasoningTopologyBuilder
from cognition.meta_fabric.reporter import MetaFabricReporter
from cognition.meta_fabric.schemas import (
    AutonomousCognitionAdaptation,
    IntelligenceLineage,
    LongHorizonCognition,
    MetaCognitionGraph,
    MetaFabricReport,
    MultiDomainSynthesis,
    RecursiveReasoningTopology,
    SemanticCivilizationMemory,
)
from cognition.meta_fabric.semantic_memory import SemanticCivilizationMemoryEngine


# ---------------------------------------------------------------------------
# Schema model tests
# ---------------------------------------------------------------------------

class TestMetaCognitionGraph:
    """Tests for the MetaCognitionGraph Pydantic model."""

    def test_valid_graph_defaults(self):
        """A graph with only graph_id should use all defaults."""
        g = MetaCognitionGraph(graph_id="g-1")
        assert g.graph_id == "g-1"
        assert g.nodes == []
        assert g.edges == []
        assert g.recursion_depth == 0
        assert g.self_referential_loops == 0
        assert g.meta_reasoning_score == 0.0
        assert g.graph_density == 0.0

    def test_graph_with_data(self):
        """A graph with full data preserves all field values."""
        g = MetaCognitionGraph(
            graph_id="g-2",
            nodes=[{"id": "n1"}, {"id": "n2"}],
            edges=[{"source": "n1", "target": "n2"}],
            recursion_depth=3,
            self_referential_loops=1,
            meta_reasoning_score=0.85,
            graph_density=0.5,
        )
        assert len(g.nodes) == 2
        assert len(g.edges) == 1
        assert g.recursion_depth == 3
        assert g.self_referential_loops == 1
        assert g.meta_reasoning_score == 0.85
        assert g.graph_density == 0.5


class TestRecursiveReasoningTopology:
    """Tests for the RecursiveReasoningTopology Pydantic model."""

    def test_valid_topology_defaults(self):
        t = RecursiveReasoningTopology(topology_id="t-1")
        assert t.reasoning_layers == 0
        assert t.recursive_paths == []
        assert t.max_recursion_depth == 0
        assert t.topology_stability == 0.0
        assert t.cycle_detected is False

    def test_topology_with_cycle(self):
        t = RecursiveReasoningTopology(
            topology_id="t-2",
            reasoning_layers=4,
            recursive_paths=[["a", "b", "a"], ["c", "d"]],
            max_recursion_depth=3,
            cycle_detected=True,
        )
        assert t.reasoning_layers == 4
        assert len(t.recursive_paths) == 2
        assert t.cycle_detected is True


class TestIntelligenceLineage:
    """Tests for the IntelligenceLineage Pydantic model."""

    def test_lineage_defaults(self):
        il = IntelligenceLineage(lineage_id="l-1", source_intelligence="root")
        assert il.source_intelligence == "root"
        assert il.derived_intelligences == []
        assert il.propagation_hops == 0
        assert il.lineage_hash == ""
        assert il.lineage_integrity_pct == 100.0

    def test_lineage_with_derived(self):
        il = IntelligenceLineage(
            lineage_id="l-2",
            source_intelligence="root",
            derived_intelligences=["child1", "child2"],
            propagation_hops=2,
            lineage_hash="abc123",
            lineage_integrity_pct=97.0,
        )
        assert len(il.derived_intelligences) == 2
        assert il.propagation_hops == 2
        assert il.lineage_hash == "abc123"


class TestAutonomousCognitionAdaptation:
    """Tests for the AutonomousCognitionAdaptation Pydantic model."""

    def test_adaptation_defaults(self):
        a = AutonomousCognitionAdaptation(
            adaptation_id="a-1",
            stimulus="test-stimulus",
            pre_adaptation_state="initial",
            post_adaptation_state="final",
        )
        assert a.adaptation_success is False
        assert a.adaptation_signature == ""
        assert a.adaptation_speed_ms == 0.0

    def test_adaptation_successful(self):
        a = AutonomousCognitionAdaptation(
            adaptation_id="a-2",
            stimulus="trigger",
            pre_adaptation_state="idle",
            post_adaptation_state="active",
            adaptation_speed_ms=1.5,
            adaptation_success=True,
            adaptation_signature="sig-001",
        )
        assert a.adaptation_success is True
        assert a.adaptation_speed_ms == 1.5
        assert a.adaptation_signature == "sig-001"


class TestSemanticCivilizationMemory:
    """Tests for the SemanticCivilizationMemory Pydantic model."""

    def test_memory_defaults(self):
        m = SemanticCivilizationMemory(memory_id="m-1")
        assert m.memory_type == "general"
        assert m.storage_tier == "hot"
        assert m.memory_integrity == 100.0
        assert m.linked_lineages == []

    def test_memory_cold_tier(self):
        m = SemanticCivilizationMemory(
            memory_id="m-2",
            memory_type="episodic",
            content_snapshot_hash="deadbeef",
            storage_tier="cold",
            retrieval_latency_ms=12.0,
            memory_integrity=88.0,
            linked_lineages=["l-1"],
        )
        assert m.storage_tier == "cold"
        assert m.retrieval_latency_ms == 12.0
        assert len(m.linked_lineages) == 1


class TestMultiDomainSynthesis:
    """Tests for the MultiDomainSynthesis Pydantic model."""

    def test_synthesis_defaults(self):
        s = MultiDomainSynthesis(synthesis_id="s-1")
        assert s.source_domains == []
        assert s.synthesized_insight == ""
        assert s.synthesis_confidence == 0.0
        assert s.cross_domain_links == 0

    def test_synthesis_with_domains(self):
        s = MultiDomainSynthesis(
            synthesis_id="s-2",
            source_domains=["physics", "biology"],
            synthesized_insight="cross-pollination",
            synthesis_confidence=0.9,
            cross_domain_links=1,
            synthesis_hash="hash123",
        )
        assert len(s.source_domains) == 2
        assert s.synthesized_insight == "cross-pollination"


class TestLongHorizonCognition:
    """Tests for the LongHorizonCognition Pydantic model."""

    def test_horizon_defaults(self):
        h = LongHorizonCognition(cognition_id="h-1")
        assert h.forecast_horizon_days == 30
        assert h.projected_scenarios == []
        assert h.confidence_bands == {}
        assert h.long_term_stability == 0.0
        assert h.generated_at is not None

    def test_horizon_with_scenarios(self):
        h = LongHorizonCognition(
            cognition_id="h-2",
            forecast_horizon_days=90,
            projected_scenarios=[{"label": "optimistic", "probability": 0.7}],
            confidence_bands={"optimistic": 0.7},
            long_term_stability=0.65,
        )
        assert h.forecast_horizon_days == 90
        assert len(h.projected_scenarios) == 1
        assert h.confidence_bands["optimistic"] == 0.7


class TestMetaFabricReport:
    """Tests for the MetaFabricReport Pydantic model."""

    def test_report_roundtrip(self):
        """Report can hold the full aggregation of all sub-models."""
        mg = MetaCognitionGraph(graph_id="g-r")
        report = MetaFabricReport(
            report_id="CMF-20260101-120000-abc",
            meta_graph=mg,
            overall_cognition_score=0.75,
            summary="all clear",
        )
        assert report.report_id == "CMF-20260101-120000-abc"
        assert report.meta_graph.graph_id == "g-r"
        assert report.overall_cognition_score == 0.75
        assert report.topologies == []
        assert report.lineages == []
        assert report.adaptations == []
        assert report.memories == []
        assert report.syntheses == []
        assert report.long_horizon_cognitions == []


# ---------------------------------------------------------------------------
# Component builder tests
# ---------------------------------------------------------------------------

class TestMetaCognitionGraphBuilder:
    """Tests for the MetaCognitionGraphBuilder component."""

    def test_build_empty(self):
        builder = MetaCognitionGraphBuilder()
        result = builder.build({})
        assert "graph_id" in result
        assert result["nodes"] == []
        assert result["edges"] == []
        assert result["meta_reasoning_score"] == 0.0
        assert result["graph_density"] == 0.0

    def test_build_with_nodes_and_edges(self):
        builder = MetaCognitionGraphBuilder()
        data = {
            "graph_id": "g-test",
            "nodes": [
                {"id": "n1", "recursion_depth": 5},
                {"id": "n2", "recursion_depth": 3},
                {"id": "n3", "recursion_depth": 0},
            ],
            "edges": [
                {"source": "n1", "target": "n2"},
                {"source": "n2", "target": "n3"},
                {"source": "n1", "target": "n1"},  # self-loop
            ],
        }
        result = builder.build(data)
        assert result["graph_id"] == "g-test"
        assert len(result["nodes"]) == 3
        assert len(result["edges"]) == 3
        assert result["recursion_depth"] == 5
        assert result["self_referential_loops"] == 1
        assert result["meta_reasoning_score"] > 0.0
        assert result["graph_density"] > 0.0

    def test_to_schema(self):
        builder = MetaCognitionGraphBuilder()
        result = builder.build({"graph_id": "g-s"})
        schema = builder.to_schema(result)
        assert isinstance(schema, MetaCognitionGraph)
        assert schema.graph_id == "g-s"


class TestRecursiveReasoningTopologyBuilder:
    """Tests for the RecursiveReasoningTopologyBuilder component."""

    def test_build_basic(self):
        builder = RecursiveReasoningTopologyBuilder()
        data = {
            "topology_id": "t-basic",
            "reasoning_layers": 3,
            "recursive_paths": [["x", "y", "z"], ["a", "b"]],
        }
        result = builder.build(data)
        assert result["topology_id"] == "t-basic"
        assert result["reasoning_layers"] == 3
        assert result["max_recursion_depth"] == 3
        assert result["cycle_detected"] is False

    def test_build_cycle_detection(self):
        builder = RecursiveReasoningTopologyBuilder()
        data = {
            "topology_id": "t-cycle",
            "recursive_paths": [["a", "b", "c", "a"]],
        }
        result = builder.build(data)
        assert result["cycle_detected"] is True

    def test_to_schema(self):
        builder = RecursiveReasoningTopologyBuilder()
        result = builder.build({})
        schema = builder.to_schema(result)
        assert isinstance(schema, RecursiveReasoningTopology)


class TestIntelligenceLineagePropagator:
    """Tests for the IntelligenceLineagePropagator component."""

    def test_propagate_basic(self):
        propagator = IntelligenceLineagePropagator()
        data = {
            "lineage_id": "il-1",
            "source_intelligence": "root-knowledge",
            "derived_intelligences": ["branch-a", "branch-b"],
        }
        result = propagator.propagate(data)
        assert result["source_intelligence"] == "root-knowledge"
        assert len(result["derived_intelligences"]) == 2
        assert result["propagation_hops"] == 2
        assert len(result["lineage_hash"]) == 64  # SHA-256 hex
        assert result["lineage_integrity_pct"] < 100.0  # decays with hops

    def test_propagate_zero_hops(self):
        propagator = IntelligenceLineagePropagator()
        data = {"source_intelligence": "root"}
        result = propagator.propagate(data)
        assert result["propagation_hops"] == 0
        assert result["lineage_integrity_pct"] == 100.0

    def test_to_schema(self):
        propagator = IntelligenceLineagePropagator()
        result = propagator.propagate({"source_intelligence": "s"})
        schema = propagator.to_schema(result)
        assert isinstance(schema, IntelligenceLineage)
        assert schema.lineage_hash == result["lineage_hash"]


class TestAutonomousCognitionAdapter:
    """Tests for the AutonomousCognitionAdapter component."""

    def test_adapt_success(self):
        adapter = AutonomousCognitionAdapter()
        data = {
            "adaptation_id": "ad-1",
            "stimulus": "new_input",
            "pre_adaptation_state": "idle",
        }
        result = adapter.adapt(data)
        assert result["adaptation_success"] is True
        assert result["post_adaptation_state"] == "adapted(idle)"
        assert len(result["adaptation_signature"]) == 16

    def test_adapt_empty_stimulus_fails(self):
        adapter = AutonomousCognitionAdapter()
        data = {"stimulus": ""}
        result = adapter.adapt(data)
        assert result["adaptation_success"] is False
        assert result["post_adaptation_state"] == ""

    def test_to_schema(self):
        adapter = AutonomousCognitionAdapter()
        result = adapter.adapt({"stimulus": "test"})
        schema = adapter.to_schema(result)
        assert isinstance(schema, AutonomousCognitionAdaptation)
        assert schema.adaptation_success is True


class TestSemanticCivilizationMemoryEngine:
    """Tests for the SemanticCivilizationMemoryEngine component."""

    def test_store_basic(self):
        engine = SemanticCivilizationMemoryEngine()
        data = {
            "memory_id": "mem-1",
            "memory_type": "episodic",
            "content": "hello world",
            "storage_tier": "warm",
            "linked_lineages": ["l1", "l2"],
        }
        result = engine.store(data)
        assert result["memory_type"] == "episodic"
        assert result["storage_tier"] == "warm"
        assert len(result["content_snapshot_hash"]) == 64
        assert result["memory_integrity"] == 94.0  # 90 + 2*2

    def test_store_hot_tier_default(self):
        engine = SemanticCivilizationMemoryEngine()
        result = engine.store({"content": "test"})
        assert result["storage_tier"] == "hot"
        assert result["retrieval_latency_ms"] > 0.0

    def test_to_schema(self):
        engine = SemanticCivilizationMemoryEngine()
        result = engine.store({"memory_id": "m-s"})
        schema = engine.to_schema(result)
        assert isinstance(schema, SemanticCivilizationMemory)
        assert schema.memory_id == "m-s"


class TestMultiDomainSynthesisEngine:
    """Tests for the MultiDomainSynthesisEngine component."""

    def test_synthesize_basic(self):
        engine = MultiDomainSynthesisEngine()
        data = {
            "synthesis_id": "syn-1",
            "source_domains": ["physics", "chemistry", "biology"],
            "insights": [
                "energy conservation",
                "reaction rates",
                "evolution",
                "energy conservation",  # duplicate
            ],
        }
        result = engine.synthesize(data)
        assert len(result["source_domains"]) == 3
        assert result["cross_domain_links"] == 3  # C(3,2)
        assert result["synthesis_confidence"] > 0.0
        assert len(result["synthesis_hash"]) == 64
        # Duplicate insight should be deduped
        assert "energy conservation" in result["synthesized_insight"]

    def test_synthesize_single_domain(self):
        engine = MultiDomainSynthesisEngine()
        data = {"source_domains": ["math"], "insights": ["calculus"]}
        result = engine.synthesize(data)
        assert result["cross_domain_links"] == 0

    def test_to_schema(self):
        engine = MultiDomainSynthesisEngine()
        result = engine.synthesize({})
        schema = engine.to_schema(result)
        assert isinstance(schema, MultiDomainSynthesis)


class TestLongHorizonCognitionEngine:
    """Tests for the LongHorizonCognitionEngine component."""

    def test_project_basic(self):
        engine = LongHorizonCognitionEngine()
        data = {
            "cognition_id": "h-proj",
            "forecast_horizon_days": 60,
            "scenarios": [
                {"label": "best_case", "probability": 0.3},
                {"label": "worst_case", "probability": 0.1},
                {"label": "baseline", "probability": 0.6},
            ],
        }
        result = engine.project(data)
        assert result["cognition_id"] == "h-proj"
        assert result["forecast_horizon_days"] == 60
        assert len(result["projected_scenarios"]) == 3
        assert len(result["confidence_bands"]) == 3
        assert result["confidence_bands"]["best_case"] == 0.3
        assert result["long_term_stability"] > 0.0

    def test_project_empty(self):
        engine = LongHorizonCognitionEngine()
        result = engine.project({})
        assert result["forecast_horizon_days"] == 30
        assert result["projected_scenarios"] == []
        assert result["confidence_bands"] == {}
        assert result["generated_at"] is not None

    def test_to_schema(self):
        engine = LongHorizonCognitionEngine()
        result = engine.project({})
        schema = engine.to_schema(result)
        assert isinstance(schema, LongHorizonCognition)


# ---------------------------------------------------------------------------
# MetaFabricEngine tests
# ---------------------------------------------------------------------------

class TestMetaFabricEngine:
    """Tests for the MetaFabricEngine singleton and assess pipeline."""

    def test_singleton(self):
        """Engine should return the same instance across multiple constructions."""
        e1 = MetaFabricEngine()
        e2 = MetaFabricEngine()
        assert e1 is e2

    def test_assess_empty(self):
        """Assess with empty data should return a valid report with defaults."""
        MetaFabricEngine.reset_instance()
        engine = MetaFabricEngine()
        report = engine.assess({})
        assert isinstance(report, MetaFabricReport)
        assert report.report_id.startswith("CMF-")
        assert report.overall_cognition_score == 0.0
        assert report.summary != ""

    def test_assess_full_pipeline(self):
        """Assess with complete data for all 7 components."""
        MetaFabricEngine.reset_instance()
        engine = MetaFabricEngine()
        data = {
            "meta_cognition_data": {
                "graph_id": "g-full",
                "nodes": [
                    {"id": "n1", "recursion_depth": 2},
                    {"id": "n2", "recursion_depth": 1},
                ],
                "edges": [
                    {"source": "n1", "target": "n2"},
                ],
            },
            "reasoning_data": [
                {
                    "topology_id": "t-full",
                    "reasoning_layers": 5,
                    "recursive_paths": [["a", "b", "c", "d", "e"]],
                },
            ],
            "lineage_data": [
                {
                    "lineage_id": "l-full",
                    "source_intelligence": "root",
                    "derived_intelligences": ["child1"],
                },
            ],
            "adaptation_data": [
                {
                    "adaptation_id": "a-full",
                    "stimulus": "trigger",
                    "pre_adaptation_state": "idle",
                },
            ],
            "memory_data": [
                {
                    "memory_id": "m-full",
                    "content": "some memory content",
                },
            ],
            "synthesis_data": [
                {
                    "synthesis_id": "s-full",
                    "source_domains": ["domain-a", "domain-b"],
                    "insights": ["insight 1"],
                },
            ],
            "horizon_data": [
                {
                    "cognition_id": "h-full",
                    "forecast_horizon_days": 45,
                    "scenarios": [{"label": "base", "probability": 0.8}],
                },
            ],
        }
        report = engine.assess(data)
        assert report.report_id.startswith("CMF-")
        assert report.meta_graph.graph_id == "g-full"
        assert len(report.topologies) == 1
        assert len(report.lineages) == 1
        assert len(report.adaptations) == 1
        assert len(report.memories) == 1
        assert len(report.syntheses) == 1
        assert len(report.long_horizon_cognitions) == 1
        assert report.overall_cognition_score > 0.0
        assert report.summary != ""

    def test_report_id_format(self):
        """Report ID matches CMF-YYYYMMDD-HHMMSS-xxxxxxxx format."""
        MetaFabricEngine.reset_instance()
        engine = MetaFabricEngine()
        report = engine.assess({})
        pattern = r"^CMF-\d{8}-\d{6}-[0-9a-f]{8}$"
        assert re.match(pattern, report.report_id), f"Bad report_id: {report.report_id}"


# ---------------------------------------------------------------------------
# MetaFabricReporter tests
# ---------------------------------------------------------------------------

class TestMetaFabricReporter:
    """Tests for the MetaFabricReporter export functions."""

    @pytest.fixture
    def sample_report(self) -> MetaFabricReport:
        """Build a sample report for reporter tests."""
        MetaFabricEngine.reset_instance()
        engine = MetaFabricEngine()
        return engine.assess({
            "meta_cognition_data": {
                "graph_id": "g-rep",
                "nodes": [{"id": "x"}, {"id": "y"}],
                "edges": [{"source": "x", "target": "y"}],
            },
            "reasoning_data": [{"topology_id": "t-rep", "reasoning_layers": 2}],
            "lineage_data": [{"source_intelligence": "root-rep"}],
        })

    def test_export_json(self, sample_report):
        reporter = MetaFabricReporter()
        result = reporter.export_json(sample_report)
        assert isinstance(result, str)
        parsed = json.loads(result)
        assert parsed["report_id"] == sample_report.report_id
        assert parsed["meta_graph"]["graph_id"] == "g-rep"

    def test_export_markdown(self, sample_report):
        reporter = MetaFabricReporter()
        result = reporter.export_markdown(sample_report)
        assert f"# MetaFabric Report: {sample_report.report_id}" in result
        assert "## Meta-Cognition Graph" in result
        assert "## Recursive Reasoning Topologies" in result
        assert "## Intelligence Lineages" in result

    def test_export_html(self, sample_report):
        reporter = MetaFabricReporter()
        result = reporter.export_html(sample_report)
        assert "<!DOCTYPE html>" in result
        assert sample_report.report_id in result
        assert "</html>" in result

    def test_export_grafana_json(self, sample_report):
        reporter = MetaFabricReporter()
        result = reporter.export_grafana_json(sample_report)
        assert isinstance(result, str)
        parsed = json.loads(result)
        assert "title" in parsed
        assert "panels" in parsed
        assert len(parsed["panels"]) > 0
