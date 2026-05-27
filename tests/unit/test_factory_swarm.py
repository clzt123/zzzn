"""tests/unit/test_factory_swarm.py -- tests for swarm/factory_swarm package"""

from __future__ import annotations

import json
import os
import tempfile
import threading

import pytest

from swarm.factory_swarm.schemas import (
    PREFIX,
    FederatedLearningRound,
    CrossFactoryPattern,
    FederatedRCAIntelligence,
    RegionalAnomalyCorrelation,
    SwarmReliabilityOptimization,
    SwarmKnowledgeGraph,
    FactoryNeighborTopology,
    FactorySwarmReport,
)
from swarm.factory_swarm.federated_learning import FederatedLearningCoordinator
from swarm.factory_swarm.pattern_propagation import CrossFactoryPatternPropagator
from swarm.factory_swarm.federated_rca import FederatedRCAEngine
from swarm.factory_swarm.anomaly_correlation import RegionalAnomalyCorrelator
from swarm.factory_swarm.reliability_optimizer import SwarmReliabilityOptimizer
from swarm.factory_swarm.knowledge_graph import SwarmKnowledgeGraphBuilder
from swarm.factory_swarm.topology import FactoryNeighborTopologyManager
from swarm.factory_swarm.engine import FactorySwarmEngine
from swarm.factory_swarm.reporter import FactorySwarmReporter


# ============================================================================
# Helpers
# ============================================================================


def _build_sample_report() -> FactorySwarmReport:
    FactorySwarmEngine.reset_instance()
    engine = FactorySwarmEngine.get_instance()
    data = {
        "federated_learning": {
            "factory_count": 2,
            "model_updates": ["update_1"],
            "aggregation_method": "fedavg",
            "round_accuracy": 0.85,
            "privacy_budget": 1.2,
        },
        "cross_factory_pattern": {
            "source_factories": ["f1"],
            "target_factories": ["f2"],
            "pattern_signature": "quality-drop",
            "propagation_confidence": 0.73,
        },
        "federated_rca": {
            "contributing_factories": ["f1", "f2"],
            "root_cause_candidates": ["rc1"],
            "federated_confidence": 0.81,
            "total_factories": 3,
        },
        "regional_anomaly": {
            "region": "eu",
            "factories_in_region": ["f_eu1"],
            "anomaly_types": ["spike"],
            "correlation_strength": 0.65,
        },
        "reliability_optimization": {
            "factory_reliabilities": [0.7, 0.8, 0.9],
            "optimization_gain": 0.12,
        },
        "knowledge_graph": {
            "nodes": ["a", "b", "c", "d"],
            "edges": ["a-b", "b-c"],
            "knowledge_coverage": 0.55,
        },
        "factory_topology": {
            "factory_nodes": ["f1", "f2", "f3"],
            "neighbor_links": ["f1-f2"],
            "topology_stability": 0.91,
            "communication_latency": 3.0,
        },
    }
    return engine.assess(data)


# ============================================================================
# Schema default tests
# ============================================================================


class TestFederatedLearningRoundDefaults:
    def test_default_factory_count_is_zero(self) -> None:
        obj = FederatedLearningRound()
        assert obj.factory_count == 0

    def test_default_round_id_has_prefix(self) -> None:
        obj = FederatedLearningRound()
        assert obj.round_id.startswith(f"{PREFIX}-FL-")
        assert len(obj.round_id) > 10


class TestCrossFactoryPatternDefaults:
    def test_default_confidence_zero(self) -> None:
        obj = CrossFactoryPattern()
        assert obj.propagation_confidence == 0.0

    def test_default_lists_empty(self) -> None:
        obj = CrossFactoryPattern()
        assert obj.source_factories == []
        assert obj.target_factories == []


class TestFederatedRCAIntelligenceDefaults:
    def test_default_confidence_zero(self) -> None:
        obj = FederatedRCAIntelligence()
        assert obj.federated_confidence == 0.0
        assert obj.rca_convergence == 0.0

    def test_default_id_has_prefix(self) -> None:
        obj = FederatedRCAIntelligence()
        assert obj.rca_id.startswith(f"{PREFIX}-FR-")


class TestRegionalAnomalyCorrelationDefaults:
    def test_default_fields(self) -> None:
        obj = RegionalAnomalyCorrelation()
        assert obj.region == ""
        assert obj.factories_in_region == []
        assert obj.correlation_strength == 0.0
        assert obj.significance_level == 0.0


class TestSwarmReliabilityOptimizationDefaults:
    def test_default_fields(self) -> None:
        obj = SwarmReliabilityOptimization()
        assert obj.factory_reliabilities == []
        assert obj.swarm_reliability == 0.0
        assert obj.optimization_gain == 0.0


class TestSwarmKnowledgeGraphDefaults:
    def test_default_fields(self) -> None:
        obj = SwarmKnowledgeGraph()
        assert obj.nodes == []
        assert obj.edges == []
        assert obj.graph_density == 0.0


class TestFactoryNeighborTopologyDefaults:
    def test_default_fields(self) -> None:
        obj = FactoryNeighborTopology()
        assert obj.factory_nodes == []
        assert obj.neighbor_links == []
        assert obj.communication_latency == 0.0


class TestFactorySwarmReportDefaults:
    def test_default_report(self) -> None:
        obj = FactorySwarmReport()
        assert obj.report_id.startswith(f"{PREFIX}-")
        assert obj.overall_swarm_score == 0.0
        assert obj.summary == ""

    def test_default_all_subschemas_none(self) -> None:
        obj = FactorySwarmReport()
        assert obj.federated_learning is None
        assert obj.cross_factory_pattern is None
        assert obj.federated_rca is None
        assert obj.region_anomaly is None
        assert obj.reliability_optimization is None
        assert obj.knowledge_graph is None
        assert obj.factory_topology is None


# ============================================================================
# Schema custom values
# ============================================================================


class TestSchemaCustomValues:
    def test_full_custom_report(self) -> None:
        fl = FederatedLearningRound(
            factory_count=5,
            model_updates=["gradient_a", "gradient_b"],
            aggregation_method="fedavg",
            round_accuracy=0.92,
            privacy_budget=1.5,
            learning_round_hash="abc123",
        )
        report = FactorySwarmReport(
            federated_learning=fl,
            overall_swarm_score=0.88,
            summary="Test summary",
        )
        assert report.federated_learning is not None
        assert report.federated_learning.factory_count == 5
        assert report.overall_swarm_score == 0.88
        assert report.summary == "Test summary"


# ============================================================================
# Component run(None) tests
# ============================================================================


class TestFederatedLearningRunNone:
    def test_run_none(self) -> None:
        result = FederatedLearningCoordinator().run(None)
        assert result["factory_count"] == 0
        assert result["model_updates"] == []
        assert result["aggregation_method"] == ""
        assert result["round_accuracy"] == 0.0
        assert result["privacy_budget"] == 0.0
        assert len(result["learning_round_hash"]) == 64


class TestCrossFactoryPatternRunNone:
    def test_run_none(self) -> None:
        result = CrossFactoryPatternPropagator().run(None)
        assert result["source_factories"] == []
        assert result["target_factories"] == []
        assert result["propagation_confidence"] == 0.0
        assert len(result["pattern_hash"]) == 64


class TestFederatedRCARunNone:
    def test_run_none(self) -> None:
        result = FederatedRCAEngine().run(None)
        assert result["contributing_factories"] == []
        assert result["root_cause_candidates"] == []
        assert result["federated_confidence"] == 0.0
        assert len(result["rca_hash"]) == 64


class TestRegionalAnomalyRunNone:
    def test_run_none(self) -> None:
        result = RegionalAnomalyCorrelator().run(None)
        assert result["region"] == ""
        assert result["factories_in_region"] == []
        assert result["correlation_strength"] == 0.0
        assert len(result["correlation_hash"]) == 64


class TestReliabilityOptimizerRunNone:
    def test_run_none(self) -> None:
        result = SwarmReliabilityOptimizer().run(None)
        assert result["factory_reliabilities"] == []
        assert result["swarm_reliability"] == 0.0
        assert len(result["optimization_hash"]) == 64


class TestKnowledgeGraphRunNone:
    def test_run_none(self) -> None:
        result = SwarmKnowledgeGraphBuilder().run(None)
        assert result["nodes"] == []
        assert result["edges"] == []
        assert result["graph_density"] == 0.0
        assert len(result["graph_hash"]) == 64


class TestTopologyRunNone:
    def test_run_none(self) -> None:
        result = FactoryNeighborTopologyManager().run(None)
        assert result["factory_nodes"] == []
        assert result["neighbor_links"] == []
        assert len(result["topology_hash"]) == 64


# ============================================================================
# Component run(custom_data) tests
# ============================================================================


class TestFederatedLearningCustom:
    def test_run_custom(self) -> None:
        data = {
            "factory_count": 3,
            "model_updates": ["update_1", "update_2"],
            "aggregation_method": "fedprox",
            "round_accuracy": 0.85,
            "privacy_budget": 2.0,
        }
        result = FederatedLearningCoordinator().run(data)
        assert result["factory_count"] == 3
        assert result["model_updates"] == ["update_1", "update_2"]
        assert result["aggregation_method"] == "fedprox"
        assert result["round_accuracy"] == 0.85
        assert result["privacy_budget"] == 2.0


class TestCrossFactoryPatternCustom:
    def test_run_custom(self) -> None:
        data = {
            "source_factories": ["f1", "f2"],
            "target_factories": ["f3"],
            "pattern_signature": "quality-degradation",
            "propagation_confidence": 0.75,
        }
        result = CrossFactoryPatternPropagator().run(data)
        assert result["source_factories"] == ["f1", "f2"]
        assert result["target_factories"] == ["f3"]
        assert result["pattern_signature"] == "quality-degradation"
        assert result["propagation_confidence"] == 0.75


class TestFederatedRCACustom:
    def test_run_custom(self) -> None:
        data = {
            "contributing_factories": ["f1", "f2", "f3"],
            "root_cause_candidates": ["rc1", "rc2"],
            "federated_confidence": 0.9,
            "total_factories": 5,
        }
        result = FederatedRCAEngine().run(data)
        assert result["contributing_factories"] == ["f1", "f2", "f3"]
        assert result["root_cause_candidates"] == ["rc1", "rc2"]
        assert result["federated_confidence"] == 0.9
        assert result["rca_convergence"] == 3.0 / 5.0


class TestRegionalAnomalyCustom:
    def test_run_custom(self) -> None:
        data = {
            "region": "emea",
            "factories_in_region": ["f_a", "f_b"],
            "anomaly_types": ["latency_spike", "error_burst"],
            "correlation_strength": 0.8,
        }
        result = RegionalAnomalyCorrelator().run(data)
        assert result["region"] == "emea"
        assert result["correlation_strength"] == 0.8
        assert result["significance_level"] == round(0.8 * 0.95, 4)


class TestReliabilityOptimizerCustom:
    def test_run_custom(self) -> None:
        data = {
            "factory_reliabilities": [0.7, 0.8, 0.9],
        }
        result = SwarmReliabilityOptimizer().run(data)
        assert result["factory_reliabilities"] == [0.7, 0.8, 0.9]
        assert result["swarm_reliability"] == round((0.7 + 0.8 + 0.9) / 3, 4)


class TestKnowledgeGraphCustom:
    def test_run_custom(self) -> None:
        data = {
            "nodes": ["a", "b", "c", "d"],
            "edges": ["a->b", "b->c", "c->d"],
            "knowledge_coverage": 0.6,
        }
        result = SwarmKnowledgeGraphBuilder().run(data)
        assert result["nodes"] == ["a", "b", "c", "d"]
        assert result["edges"] == ["a->b", "b->c", "c->d"]
        # 4 nodes, max edges = 6, 3 edges => density = 0.5
        assert result["graph_density"] == 0.5


class TestTopologyCustom:
    def test_run_custom(self) -> None:
        data = {
            "factory_nodes": ["f1", "f2", "f3"],
            "neighbor_links": ["f1-f2", "f2-f3"],
            "topology_stability": 0.95,
            "communication_latency": 12.5,
        }
        result = FactoryNeighborTopologyManager().run(data)
        assert result["factory_nodes"] == ["f1", "f2", "f3"]
        assert result["topology_stability"] == 0.95
        assert result["communication_latency"] == 12.5


# ============================================================================
# Component to_schema() tests
# ============================================================================


class TestFederatedLearningToSchema:
    def test_to_schema(self) -> None:
        result = {"factory_count": 2, "round_accuracy": 0.9, "learning_round_hash": "h1"}
        schema = FederatedLearningCoordinator().to_schema(result)
        assert isinstance(schema, FederatedLearningRound)
        assert schema.factory_count == 2
        assert schema.round_accuracy == 0.9
        assert schema.learning_round_hash == "h1"


class TestCrossFactoryPatternToSchema:
    def test_to_schema(self) -> None:
        result = {"source_factories": ["f1"], "propagation_confidence": 0.7, "pattern_hash": "h2"}
        schema = CrossFactoryPatternPropagator().to_schema(result)
        assert isinstance(schema, CrossFactoryPattern)
        assert schema.propagation_confidence == 0.7
        assert schema.pattern_hash == "h2"


class TestFederatedRCAToSchema:
    def test_to_schema(self) -> None:
        result = {"contributing_factories": ["f1"], "federated_confidence": 0.8, "rca_hash": "h3"}
        schema = FederatedRCAEngine().to_schema(result)
        assert isinstance(schema, FederatedRCAIntelligence)
        assert schema.federated_confidence == 0.8
        assert schema.rca_hash == "h3"


class TestRegionalAnomalyToSchema:
    def test_to_schema(self) -> None:
        result = {"region": "emea", "correlation_strength": 0.6, "correlation_hash": "h4"}
        schema = RegionalAnomalyCorrelator().to_schema(result)
        assert isinstance(schema, RegionalAnomalyCorrelation)
        assert schema.correlation_strength == 0.6
        assert schema.region == "emea"


class TestReliabilityOptimizerToSchema:
    def test_to_schema(self) -> None:
        result = {"factory_reliabilities": [0.9], "swarm_reliability": 0.9, "optimization_hash": "h5"}
        schema = SwarmReliabilityOptimizer().to_schema(result)
        assert isinstance(schema, SwarmReliabilityOptimization)
        assert schema.swarm_reliability == 0.9
        assert schema.optimization_hash == "h5"


class TestKnowledgeGraphToSchema:
    def test_to_schema(self) -> None:
        result = {"nodes": ["n1"], "graph_density": 0.3, "graph_hash": "h6"}
        schema = SwarmKnowledgeGraphBuilder().to_schema(result)
        assert isinstance(schema, SwarmKnowledgeGraph)
        assert schema.graph_density == 0.3
        assert schema.graph_hash == "h6"


class TestTopologyToSchema:
    def test_to_schema(self) -> None:
        result = {"factory_nodes": ["f1"], "topology_stability": 0.88, "topology_hash": "h7"}
        schema = FactoryNeighborTopologyManager().to_schema(result)
        assert isinstance(schema, FactoryNeighborTopology)
        assert schema.topology_stability == 0.88
        assert schema.topology_hash == "h7"


# ============================================================================
# Engine tests
# ============================================================================


class TestFactorySwarmEngine:
    def test_singleton_same_instance(self) -> None:
        FactorySwarmEngine.reset_instance()
        e1 = FactorySwarmEngine.get_instance()
        e2 = FactorySwarmEngine.get_instance()
        assert e1 is e2

    def test_reset_gives_new_instance(self) -> None:
        FactorySwarmEngine.reset_instance()
        e1 = FactorySwarmEngine.get_instance()
        FactorySwarmEngine.reset_instance()
        e2 = FactorySwarmEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self) -> None:
        FactorySwarmEngine.reset_instance()
        instances: list[FactorySwarmEngine] = []

        def get() -> None:
            instances.append(FactorySwarmEngine.get_instance())

        threads = [threading.Thread(target=get) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_empty_assess_produces_report(self) -> None:
        FactorySwarmEngine.reset_instance()
        engine = FactorySwarmEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, FactorySwarmReport)
        assert report.report_id.startswith(f"{PREFIX}-")
        assert report.federated_learning is not None
        assert report.cross_factory_pattern is not None

    def test_full_assess(self) -> None:
        FactorySwarmEngine.reset_instance()
        engine = FactorySwarmEngine.get_instance()
        data = {
            "federated_learning": {
                "factory_count": 4,
                "model_updates": ["u1", "u2"],
                "aggregation_method": "fedavg",
                "round_accuracy": 0.88,
                "privacy_budget": 1.0,
            },
            "cross_factory_pattern": {
                "source_factories": ["f1", "f2"],
                "target_factories": ["f3"],
                "pattern_signature": "quality-drift",
                "propagation_confidence": 0.72,
            },
            "federated_rca": {
                "contributing_factories": ["f1", "f2", "f3"],
                "root_cause_candidates": ["rc1"],
                "federated_confidence": 0.85,
                "total_factories": 4,
            },
            "regional_anomaly": {
                "region": "apac",
                "factories_in_region": ["fa", "fb"],
                "anomaly_types": ["type1"],
                "correlation_strength": 0.67,
            },
            "reliability_optimization": {
                "factory_reliabilities": [0.75, 0.85, 0.9],
                "optimization_gain": 0.1,
            },
            "knowledge_graph": {
                "nodes": ["n1", "n2", "n3"],
                "edges": ["n1-n2", "n2-n3"],
                "knowledge_coverage": 0.7,
            },
            "factory_topology": {
                "factory_nodes": ["f1", "f2"],
                "neighbor_links": ["f1-f2"],
                "topology_stability": 0.93,
                "communication_latency": 5.0,
            },
        }
        report = engine.assess(data)
        assert report.federated_learning is not None
        assert report.federated_learning.round_accuracy == 0.88
        assert report.cross_factory_pattern is not None
        assert report.cross_factory_pattern.propagation_confidence == 0.72
        assert report.federated_rca is not None
        assert report.federated_rca.federated_confidence == 0.85
        assert report.region_anomaly is not None
        assert report.region_anomaly.correlation_strength == 0.67
        assert report.reliability_optimization is not None
        assert report.factory_topology is not None
        assert report.factory_topology.topology_stability == 0.93
        assert 0.0 <= report.overall_swarm_score <= 1.0
        assert len(report.summary) > 0

    def test_report_id_format(self) -> None:
        FactorySwarmEngine.reset_instance()
        engine = FactorySwarmEngine.get_instance()
        report = engine.assess(None)
        # Format: SFS-YYYYMMDD-HHMMSS-XXXXXXXX
        parts = report.report_id.split("-")
        assert parts[0] == "SFS"
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # hex chars

    def test_determinism_same_data_same_hash(self) -> None:
        FactorySwarmEngine.reset_instance()
        data = {
            "federated_learning": {
                "factory_count": 2,
                "model_updates": ["u1"],
                "aggregation_method": "fedavg",
                "round_accuracy": 0.9,
                "privacy_budget": 1.0,
            },
        }
        engine1 = FactorySwarmEngine.get_instance()
        report1 = engine1.assess(data)
        FactorySwarmEngine.reset_instance()
        engine2 = FactorySwarmEngine.get_instance()
        report2 = engine2.assess(data)
        assert report1.federated_learning is not None
        assert report2.federated_learning is not None
        assert report1.federated_learning.learning_round_hash == report2.federated_learning.learning_round_hash


# ============================================================================
# Reporter tests
# ============================================================================


@pytest.fixture(name="sample_report")
def fixture_sample_report() -> FactorySwarmReport:
    return _build_sample_report()


@pytest.fixture(name="reporter_instance")
def fixture_reporter_instance() -> FactorySwarmReporter:
    tmpdir = tempfile.mkdtemp()
    return FactorySwarmReporter(tmpdir)


class TestFactorySwarmReporter:
    def test_export_json(self, reporter_instance: FactorySwarmReporter, sample_report: FactorySwarmReport) -> None:
        path = reporter_instance.export_json(sample_report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        assert "report_id" in loaded
        assert "overall_swarm_score" in loaded
        assert "federated_learning" in loaded

    def test_export_markdown(self, reporter_instance: FactorySwarmReporter, sample_report: FactorySwarmReport) -> None:
        path = reporter_instance.export_markdown(sample_report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "Factory Swarm Report" in content

    def test_export_html(self, reporter_instance: FactorySwarmReporter, sample_report: FactorySwarmReport) -> None:
        path = reporter_instance.export_html(sample_report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "<html" in content
        assert "Factory Swarm Report" in content
        assert "</html>" in content

    def test_export_grafana(self, reporter_instance: FactorySwarmReporter, sample_report: FactorySwarmReport) -> None:
        path = reporter_instance.export_grafana(sample_report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            content = json.load(f)
        assert "dashboard" in content
        assert "panels" in content["dashboard"]
        assert len(content["dashboard"]["panels"]) == 8

    def test_grafana_dashboard_title(self, reporter_instance: FactorySwarmReporter, sample_report: FactorySwarmReport) -> None:
        path = reporter_instance.export_grafana(sample_report)
        with open(path, "r", encoding="utf-8") as f:
            content = json.load(f)
        assert content["dashboard"]["title"] == "Factory Swarm Intelligence Dashboard"

    def test_grafana_panels(self, reporter_instance: FactorySwarmReporter, sample_report: FactorySwarmReport) -> None:
        path = reporter_instance.export_grafana(sample_report)
        with open(path, "r", encoding="utf-8") as f:
            content = json.load(f)
        panels = content["dashboard"]["panels"]
        titles = [p["title"] for p in panels]
        assert "Federated Learning Accuracy" in titles
        assert "Overall Swarm Score" in titles
        for panel in panels:
            assert panel["type"] == "gauge"
            assert "value" in panel
            assert panel["max"] == 100

    def test_grafana_values_valid(self, reporter_instance: FactorySwarmReporter, sample_report: FactorySwarmReport) -> None:
        path = reporter_instance.export_grafana(sample_report)
        with open(path, "r", encoding="utf-8") as f:
            content = json.load(f)
        for panel in content["dashboard"]["panels"]:
            assert 0.0 <= panel["value"] <= 1.0


# ============================================================================
# Additional tests
# ============================================================================


class TestSHA256Verification:
    def test_hash_is_valid_sha256(self) -> None:
        result = FederatedLearningCoordinator().run({"factory_count": 1})
        h = result["learning_round_hash"]
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)

    def test_different_data_produces_different_hash(self) -> None:
        r1 = FederatedLearningCoordinator().run({"factory_count": 1, "round_accuracy": 0.5})
        r2 = FederatedLearningCoordinator().run({"factory_count": 2, "round_accuracy": 0.9})
        assert r1["learning_round_hash"] != r2["learning_round_hash"]


class TestPrefixCheck:
    def test_all_ids_have_sfs_prefix(self) -> None:
        assert FederatedLearningRound().round_id.startswith("SFS-FL-")
        assert CrossFactoryPattern().pattern_id.startswith("SFS-CP-")
        assert FederatedRCAIntelligence().rca_id.startswith("SFS-FR-")
        assert RegionalAnomalyCorrelation().correlation_id.startswith("SFS-RA-")
        assert SwarmReliabilityOptimization().optimization_id.startswith("SFS-SR-")
        assert SwarmKnowledgeGraph().graph_id.startswith("SFS-SK-")
        assert FactoryNeighborTopology().topology_id.startswith("SFS-FN-")
        assert FactorySwarmReport().report_id.startswith("SFS-")


class TestListIsolation:
    def test_mutable_list_isolation(self) -> None:
        updates = ["u1", "u2"]
        obj = FederatedLearningRound(model_updates=updates)
        updates.append("u3")
        assert obj.model_updates == ["u1", "u2"]

    def test_empty_list_not_shared(self) -> None:
        o1 = FederatedLearningRound()
        o2 = FederatedLearningRound()
        o1.model_updates.append("new_update")
        assert o2.model_updates == []


class TestSchemaConfidenceBounds:
    def test_component_clamps_round_accuracy(self) -> None:
        result = FederatedLearningCoordinator().run({"round_accuracy": 1.5})
        assert result["round_accuracy"] == 1.0

    def test_component_clamps_propagation_confidence(self) -> None:
        result = CrossFactoryPatternPropagator().run({"propagation_confidence": -0.5})
        assert result["propagation_confidence"] == 0.0


class TestEngineScoreComputation:
    def test_overall_score_is_mean(self) -> None:
        FactorySwarmEngine.reset_instance()
        engine = FactorySwarmEngine.get_instance()
        data = {
            "federated_learning": {"round_accuracy": 1.0},
            "cross_factory_pattern": {"propagation_confidence": 0.0},
            "federated_rca": {"federated_confidence": 0.0},
            "regional_anomaly": {"correlation_strength": 0.0},
            "reliability_optimization": {"factory_reliabilities": [0.0], "optimization_gain": 0.0},
            "knowledge_graph": {"nodes": ["a"], "edges": []},
            "factory_topology": {"topology_stability": 0.0},
        }
        report = engine.assess(data)
        expected = round(1.0 / 7.0, 4)
        assert report.overall_swarm_score == expected


class TestComponentClassNamesDifferFromSchemas:
    def test_names_are_different(self) -> None:
        from swarm.factory_swarm import (
            FederatedLearningCoordinator as FLC,
            CrossFactoryPatternPropagator as CFPP,
            FederatedRCAEngine as FRCAE,
            RegionalAnomalyCorrelator as RAC,
            SwarmReliabilityOptimizer as SRO,
            SwarmKnowledgeGraphBuilder as SKGB,
            FactoryNeighborTopologyManager as FNTM,
        )
        assert FLC.__name__ != "FederatedLearningRound"
        assert CFPP.__name__ != "CrossFactoryPattern"
        assert FRCAE.__name__ != "FederatedRCAIntelligence"
        assert RAC.__name__ != "RegionalAnomalyCorrelation"
        assert SRO.__name__ != "SwarmReliabilityOptimization"
        assert SKGB.__name__ != "SwarmKnowledgeGraph"
        assert FNTM.__name__ != "FactoryNeighborTopology"
