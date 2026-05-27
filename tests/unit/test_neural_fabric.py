"""tests/unit/test_neural_fabric.py — tests for neural fabric package"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from neural.fabric.schemas import (
    EnterpriseSemanticGraph,
    FederatedIntelligenceMemory,
    CrossDomainReasoningGraph,
    OperationalCognitionMesh,
    StrategicIntelligenceLink,
    SemanticLineagePropagation,
    OntologyVersion,
    NeuralFabricReport,
)
from neural.fabric.semantic_graph import EnterpriseSemanticGraphBuilder
from neural.fabric.federated_memory import FederatedIntelligenceMemoryEngine
from neural.fabric.reasoning_graph import CrossDomainReasoningGraphBuilder
from neural.fabric.ops_cognition_mesh import OperationalCognitionMeshBuilder
from neural.fabric.strategic_linker import StrategicIntelligenceLinker
from neural.fabric.lineage_propagator import SemanticLineagePropagator
from neural.fabric.ontology_versioner import OntologyVersionManager
from neural.fabric.engine import NeuralFabricEngine
from neural.fabric.reporter import NeuralFabricReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestNeuralFabricSchemas:
    def test_enterprise_semantic_graph_defaults(self):
        sg = EnterpriseSemanticGraph()
        assert sg.__version__ == "1.0.0"
        assert sg.graph_name == "enterprise-semantic-graph"
        assert sg.nodes == []
        assert sg.edges == []
        assert sg.total_nodes == 0
        assert sg.total_edges == 0
        assert sg.semantic_density == 0.0
        assert sg.graph_health == "healthy"
        assert sg.id is not None

    def test_federated_intelligence_memory_defaults(self):
        fm = FederatedIntelligenceMemory()
        assert fm.__version__ == "1.0.0"
        assert fm.memory_name == "federated-intelligence-memory"
        assert fm.regions == []
        assert fm.tenant_count == 0
        assert fm.isolated_tenants == []
        assert fm.shared_intelligence == []
        assert fm.region_health == {}
        assert fm.federation_status == "connected"
        assert fm.total_memory_entries == 0

    def test_cross_domain_reasoning_graph_defaults(self):
        rg = CrossDomainReasoningGraph()
        assert rg.__version__ == "1.0.0"
        assert rg.graph_name == "cross-domain-reasoning-graph"
        assert rg.mes_nodes == []
        assert rg.rca_nodes == []
        assert rg.ops_nodes == []
        assert rg.governance_nodes == []
        assert rg.cross_domain_edges == []
        assert rg.domain_count == 4
        assert rg.coverage_pct == 0.0
        assert rg.reasoning_status == "complete"

    def test_operational_cognition_mesh_defaults(self):
        oc = OperationalCognitionMesh()
        assert oc.__version__ == "1.0.0"
        assert oc.mesh_name == "operational-cognition-mesh"
        assert oc.active_services == 0
        assert oc.cognitive_nodes == []
        assert oc.real_time_connections == 0
        assert oc.latency_ms == 0.0
        assert oc.mesh_health == "healthy"
        assert oc.throughput_per_second == 0.0

    def test_strategic_intelligence_link_defaults(self):
        sl = StrategicIntelligenceLink()
        assert sl.__version__ == "1.0.0"
        assert sl.link_name == "strategic-intelligence-link"
        assert sl.business_units == []
        assert sl.link_count == 0
        assert sl.strategic_mappings == []
        assert sl.alignment_score == 0.0
        assert sl.linkage_status == "aligned"

    def test_semantic_lineage_propagation_defaults(self):
        lp = SemanticLineagePropagation()
        assert lp.__version__ == "1.0.0"
        assert lp.lineage_name == "semantic-lineage-propagation"
        assert lp.source_entity == ""
        assert lp.target_entities == []
        assert lp.propagation_paths == []
        assert lp.lineage_depth == 0
        assert lp.propagation_pct == 0.0
        assert lp.propagation_status == "propagating"

    def test_ontology_version_defaults(self):
        ov = OntologyVersion()
        assert ov.__version__ == "1.0.0"
        assert ov.ontology_name == "neural-fabric-ontology"
        assert ov.major == 1
        assert ov.minor == 0
        assert ov.patch == 0
        assert ov.semver == "1.0.0"
        assert ov.changelog == []
        assert ov.breaking_changes is False

    def test_neural_fabric_report_version(self):
        report = NeuralFabricReport(report_id="NF-TEST")
        assert report.__version__ == "1.0.0"
        assert report.overall_status == "healthy"
        assert report.summary == ""


# ---------------------------------------------------------------------------
# EnterpriseSemanticGraphBuilder
# ---------------------------------------------------------------------------

class TestEnterpriseSemanticGraphBuilder:
    def test_build_empty(self):
        builder = EnterpriseSemanticGraphBuilder()
        result = builder.build({})
        assert result["total_nodes"] == 0
        assert result["total_edges"] == 0
        assert result["semantic_density"] == 0.0
        assert result["graph_health"] == "fragmented"

    def test_build_with_nodes(self):
        builder = EnterpriseSemanticGraphBuilder()
        nodes = [{"id": "n1"}, {"id": "n2"}, {"id": "n3"}]
        edges = [{"from": "n1", "to": "n2"}, {"from": "n2", "to": "n3"}]
        result = builder.build({"nodes": nodes, "edges": edges})
        assert result["total_nodes"] == 3
        assert result["total_edges"] == 2
        assert result["graph_health"] == "healthy"

    def test_build_dense_graph(self):
        builder = EnterpriseSemanticGraphBuilder()
        nodes = [{"id": "n1"}, {"id": "n2"}, {"id": "n3"}]
        edges = [
            {"from": "n1", "to": "n2"},
            {"from": "n1", "to": "n3"},
            {"from": "n2", "to": "n3"},
            {"from": "n2", "to": "n1"},
        ]
        result = builder.build({"nodes": nodes, "edges": edges})
        assert result["graph_health"] == "healthy"

    def test_to_schema(self):
        builder = EnterpriseSemanticGraphBuilder()
        result = builder.build({"nodes": [{"id": "n1"}], "edges": []})
        schema = builder.to_schema(result)
        assert isinstance(schema, EnterpriseSemanticGraph)
        assert schema.total_nodes == 1
        assert schema.total_edges == 0


# ---------------------------------------------------------------------------
# FederatedIntelligenceMemoryEngine
# ---------------------------------------------------------------------------

class TestFederatedIntelligenceMemoryEngine:
    def test_store_empty(self):
        engine = FederatedIntelligenceMemoryEngine()
        result = engine.store({})
        assert result["regions"] == []
        assert result["tenant_count"] == 0
        assert result["federation_status"] == "disconnected"

    def test_store_with_regions(self):
        engine = FederatedIntelligenceMemoryEngine()
        result = engine.store({
            "regions": ["us-east", "eu-west"],
            "region_health": {"us-east": "healthy", "eu-west": "degraded"},
            "shared_intelligence": [{"key": "insight-1"}],
        })
        assert result["federation_status"] == "partial"
        assert len(result["regions"]) == 2
        assert result["total_memory_entries"] == 1

    def test_to_schema(self):
        engine = FederatedIntelligenceMemoryEngine()
        result = engine.store({"regions": ["us-east"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, FederatedIntelligenceMemory)
        assert schema.federation_status == "connected"


# ---------------------------------------------------------------------------
# CrossDomainReasoningGraphBuilder
# ---------------------------------------------------------------------------

class TestCrossDomainReasoningGraphBuilder:
    def test_build_empty(self):
        builder = CrossDomainReasoningGraphBuilder()
        result = builder.build({})
        assert result["domain_count"] == 0
        assert result["coverage_pct"] == 0.0
        assert result["reasoning_status"] == "stale"

    def test_build_all_domains(self):
        builder = CrossDomainReasoningGraphBuilder()
        result = builder.build({
            "mes_nodes": [{"id": "mes-1"}],
            "rca_nodes": [{"id": "rca-1"}],
            "ops_nodes": [{"id": "ops-1"}],
            "governance_nodes": [{"id": "gov-1"}],
            "cross_domain_edges": [{"from": "mes-1", "to": "rca-1"}],
        })
        assert result["domain_count"] == 4
        assert result["coverage_pct"] == 100.0
        assert result["reasoning_status"] == "complete"

    def test_to_schema(self):
        builder = CrossDomainReasoningGraphBuilder()
        result = builder.build({"mes_nodes": [{"id": "m1"}], "rca_nodes": [{"id": "r1"}]})
        schema = builder.to_schema(result)
        assert isinstance(schema, CrossDomainReasoningGraph)
        assert schema.domain_count == 2


# ---------------------------------------------------------------------------
# OperationalCognitionMeshBuilder
# ---------------------------------------------------------------------------

class TestOperationalCognitionMeshBuilder:
    def test_build_empty(self):
        builder = OperationalCognitionMeshBuilder()
        result = builder.build({})
        assert result["active_services"] == 0
        assert result["mesh_health"] == "critical"

    def test_build_healthy(self):
        builder = OperationalCognitionMeshBuilder()
        result = builder.build({
            "cognitive_nodes": [{"id": "c1"}, {"id": "c2"}],
            "latency_ms": 100.0,
            "throughput_per_second": 1000.0,
        })
        assert result["active_services"] == 2
        assert result["mesh_health"] == "healthy"

    def test_to_schema(self):
        builder = OperationalCognitionMeshBuilder()
        result = builder.build({"cognitive_nodes": [{"id": "c1"}]})
        schema = builder.to_schema(result)
        assert isinstance(schema, OperationalCognitionMesh)
        assert schema.active_services == 1


# ---------------------------------------------------------------------------
# StrategicIntelligenceLinker
# ---------------------------------------------------------------------------

class TestStrategicIntelligenceLinker:
    def test_link_empty(self):
        linker = StrategicIntelligenceLinker()
        result = linker.link({})
        assert result["business_units"] == []
        assert result["link_count"] == 0
        assert result["alignment_score"] == 0.0

    def test_link_aligned(self):
        linker = StrategicIntelligenceLinker()
        result = linker.link({
            "business_units": ["BU-A", "BU-B"],
            "strategic_mappings": [{"from": "BU-A", "to": "BU-B"}],
            "cross_bu_intelligence": [{"shared": "insight-1"}],
        })
        assert result["link_count"] == 2
        assert result["alignment_score"] == 100.0
        assert result["linkage_status"] == "aligned"

    def test_to_schema(self):
        linker = StrategicIntelligenceLinker()
        result = linker.link({"business_units": ["BU-A"], "strategic_mappings": [{"k": "v"}]})
        schema = linker.to_schema(result)
        assert isinstance(schema, StrategicIntelligenceLink)
        assert schema.link_count == 1


# ---------------------------------------------------------------------------
# SemanticLineagePropagator
# ---------------------------------------------------------------------------

class TestSemanticLineagePropagator:
    def test_propagate_empty(self):
        propagator = SemanticLineagePropagator()
        result = propagator.propagate({})
        assert result["source_entity"] == ""
        assert result["target_entities"] == []
        assert result["propagation_status"] == "stalled"

    def test_propagate_complete(self):
        propagator = SemanticLineagePropagator()
        result = propagator.propagate({
            "source_entity": "entity-A",
            "target_entities": ["entity-B", "entity-C"],
            "propagation_paths": [
                {"from": "entity-A", "to": "entity-B"},
                {"from": "entity-A", "to": "entity-C"},
            ],
        })
        assert result["propagation_status"] == "complete"
        assert result["propagation_pct"] == 100.0
        assert result["completed_at"] is not None

    def test_to_schema(self):
        propagator = SemanticLineagePropagator()
        result = propagator.propagate({
            "source_entity": "entity-A",
            "target_entities": ["entity-B"],
            "propagation_paths": [{"from": "entity-A", "to": "entity-B"}],
        })
        schema = propagator.to_schema(result)
        assert isinstance(schema, SemanticLineagePropagation)
        assert schema.propagation_status == "complete"


# ---------------------------------------------------------------------------
# OntologyVersionManager
# ---------------------------------------------------------------------------

class TestOntologyVersionManager:
    def test_version_default(self):
        manager = OntologyVersionManager()
        result = manager.version({})
        assert result["major"] == 1
        assert result["minor"] == 0
        assert result["patch"] == 0
        assert result["semver"] == "1.0.0"

    def test_version_custom(self):
        manager = OntologyVersionManager()
        result = manager.version({"major": 2, "minor": 1, "patch": 3, "previous_version": "1.0.0"})
        assert result["semver"] == "2.1.3"
        assert result["previous_version"] == "1.0.0"

    def test_to_schema(self):
        manager = OntologyVersionManager()
        result = manager.version({"major": 1, "minor": 5})
        schema = manager.to_schema(result)
        assert isinstance(schema, OntologyVersion)
        assert schema.semver == "1.5.0"


# ---------------------------------------------------------------------------
# NeuralFabricEngine (Singleton)
# ---------------------------------------------------------------------------

class TestNeuralFabricEngine:
    def setup_method(self):
        NeuralFabricEngine.reset_instance()

    def teardown_method(self):
        NeuralFabricEngine.reset_instance()

    def test_singleton(self):
        e1 = NeuralFabricEngine.get_instance()
        e2 = NeuralFabricEngine.get_instance()
        assert e1 is e2

    def test_reset_instance(self):
        e1 = NeuralFabricEngine.get_instance()
        NeuralFabricEngine.reset_instance()
        e2 = NeuralFabricEngine.get_instance()
        assert e1 is not e2

    def test_assess_empty(self):
        engine = NeuralFabricEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, NeuralFabricReport)
        assert report.report_id.startswith("NF-")
        assert report.semantic_graph is not None
        assert report.federated_memory is not None
        assert report.reasoning_graph is not None
        assert report.ops_cognition_mesh is not None
        assert report.strategic_link is not None
        assert report.lineage_propagation is not None
        assert report.ontology_version is not None

    def test_assess_with_data(self):
        engine = NeuralFabricEngine.get_instance()
        report = engine.assess({
            "semantic_graph": {"nodes": [{"id": "n1"}, {"id": "n2"}]},
            "federated_memory": {"regions": ["us-east", "eu-west"]},
            "ontology_version": {"major": 2, "minor": 0, "patch": 0},
        })
        assert report.semantic_graph.total_nodes == 2
        assert len(report.federated_memory.regions) == 2
        assert report.ontology_version.semver == "2.0.0"

    def test_report_id_format(self):
        engine = NeuralFabricEngine.get_instance()
        report = engine.assess({})
        assert report.report_id.startswith("NF-")
        parts = report.report_id.split("-")
        assert len(parts) >= 3


# ---------------------------------------------------------------------------
# NeuralFabricReporter
# ---------------------------------------------------------------------------

class TestNeuralFabricReporter:
    def _make_report(self):
        engine = NeuralFabricEngine.get_instance()
        return engine.assess({
            "semantic_graph": {"nodes": [{"id": "n1"}, {"id": "n2"}]},
            "federated_memory": {"regions": ["us-east"]},
            "reasoning_graph": {
                "mes_nodes": [{"id": "m1"}],
                "rca_nodes": [{"id": "r1"}],
                "ops_nodes": [{"id": "o1"}],
                "governance_nodes": [{"id": "g1"}],
                "cross_domain_edges": [{"from": "m1", "to": "r1"}],
            },
            "strategic_link": {
                "business_units": ["BU-A", "BU-B"],
                "strategic_mappings": [{"k": "v"}, {"k2": "v2"}],
            },
            "lineage_propagation": {
                "source_entity": "entity-A",
                "target_entities": ["entity-B"],
                "propagation_paths": [{"from": "entity-A", "to": "entity-B"}],
            },
            "ontology_version": {"major": 1, "minor": 1, "patch": 0},
        })

    def setup_method(self):
        NeuralFabricEngine.reset_instance()

    def teardown_method(self):
        NeuralFabricEngine.reset_instance()

    def test_export_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            reporter = NeuralFabricReporter(output_dir=tmp)
            report = self._make_report()
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            content = json.loads(open(path, encoding="utf-8").read())
            assert content["overall_status"] == "warning"

    def test_export_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            reporter = NeuralFabricReporter(output_dir=tmp)
            report = self._make_report()
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            content = open(path, encoding="utf-8").read()
            assert "Neural Fabric Report" in content
            assert report.report_id in content

    def test_export_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            reporter = NeuralFabricReporter(output_dir=tmp)
            report = self._make_report()
            path = reporter.export_html(report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            content = open(path, encoding="utf-8").read()
            assert "<html" in content
            assert report.report_id in content

    def test_export_grafana_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            reporter = NeuralFabricReporter(output_dir=tmp)
            report = self._make_report()
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            assert path.endswith("_grafana.json")
            content = json.loads(open(path, encoding="utf-8").read())
            assert "dashboard" in content
            assert "title" in content["dashboard"]
            assert "panels" in content["dashboard"]
            assert len(content["dashboard"]["panels"]) > 0
            # Verify panel structure
            for panel in content["dashboard"]["panels"]:
                assert "title" in panel
                assert "type" in panel
                assert "value" in panel
                assert "max" in panel

    def test_reporter_creates_output_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "nested", "reports")
            reporter = NeuralFabricReporter(output_dir=out_dir)
            report = self._make_report()
            path = reporter.export_json(report)
            assert os.path.exists(out_dir)
            assert os.path.exists(path)
