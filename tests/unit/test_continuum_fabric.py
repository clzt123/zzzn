from __future__ import annotations

import json
import os
import tempfile
import threading

import pytest

from cognition.continuum_fabric.schemas import (
    AutonomousCognitionStabilization,
    CognitionContinuityTopology,
    ContinuumFabricReport,
    LongHorizonIntelligenceMemory,
    MetaReasoningPersistence,
    MultiGenerationalCognitionSynthesis,
    RecursiveCognitionContinuum,
    SemanticCivilizationInheritance,
)
from cognition.continuum_fabric.recursive_cognition import RecursiveCognitionContinuumBuilder
from cognition.continuum_fabric.meta_reasoning import MetaReasoningPersistenceEngine
from cognition.continuum_fabric.long_horizon_memory import LongHorizonIntelligenceMemoryEngine
from cognition.continuum_fabric.cognition_topology import CognitionContinuityTopologyBuilder
from cognition.continuum_fabric.semantic_inheritance import SemanticCivilizationInheritancePropagator
from cognition.continuum_fabric.multi_gen_synthesis import MultiGenerationalCognitionSynthesisEngine
from cognition.continuum_fabric.cognition_stabilizer import AutonomousCognitionStabilizer
from cognition.continuum_fabric.engine import ContinuumFabricEngine
from cognition.continuum_fabric.reporter import ContinuumFabricReporter


# ==============================================================================
# Schema default tests (8 tests)
# ==============================================================================


class TestRecursiveCognitionContinuumSchema:
    def test_all_defaults(self) -> None:
        obj = RecursiveCognitionContinuum()
        assert obj.__version__ == "1.0.0"
        assert obj.continuum_id.startswith("CCF-RCC-")
        assert len(obj.continuum_id) > 8
        assert obj.recursion_depth == 0
        assert obj.self_reference_loops == 0
        assert obj.recursion_stability == 0.0
        assert obj.continuum_coherence == 0.0


class TestMetaReasoningPersistenceSchema:
    def test_all_defaults(self) -> None:
        obj = MetaReasoningPersistence()
        assert obj.__version__ == "1.0.0"
        assert obj.persistence_id.startswith("CCF-MRP-")
        assert obj.reasoning_chain_length == 0
        assert obj.persistence_strength == 0.0
        assert obj.reasoning_decay_rate == 0.0
        assert obj.cross_temporal_coherence == 0.0


class TestLongHorizonIntelligenceMemorySchema:
    def test_all_defaults(self) -> None:
        obj = LongHorizonIntelligenceMemory()
        assert obj.__version__ == "1.0.0"
        assert obj.memory_id.startswith("CCF-LHM-")
        assert obj.memory_span_years == 0.0
        assert obj.memory_integrity == 0.0
        assert obj.retrieval_accuracy == 0.0
        assert obj.temporal_compression_ratio == 0.0


class TestCognitionContinuityTopologySchema:
    def test_all_defaults(self) -> None:
        obj = CognitionContinuityTopology()
        assert obj.__version__ == "1.0.0"
        assert obj.topology_id.startswith("CCF-CCT-")
        assert obj.cognitive_nodes == []
        assert obj.continuity_edges == []
        assert obj.topology_stability == 0.0
        assert obj.continuity_path_count == 0


class TestSemanticCivilizationInheritanceSchema:
    def test_all_defaults(self) -> None:
        obj = SemanticCivilizationInheritance()
        assert obj.__version__ == "1.0.0"
        assert obj.inheritance_id.startswith("CCF-SCI-")
        assert obj.source_civilization == "unknown"
        assert obj.inherited_semantics == []
        assert obj.inheritance_fidelity == 0.0
        assert obj.semantic_drift == 0.0


class TestMultiGenerationalCognitionSynthesisSchema:
    def test_all_defaults(self) -> None:
        obj = MultiGenerationalCognitionSynthesis()
        assert obj.__version__ == "1.0.0"
        assert obj.synthesis_id.startswith("CCF-MGS-")
        assert obj.generations_merged == 0
        assert obj.synthesis_quality == 0.0
        assert obj.cross_generation_insights == []
        assert obj.synthesis_confidence == 0.0


class TestAutonomousCognitionStabilizationSchema:
    def test_all_defaults(self) -> None:
        obj = AutonomousCognitionStabilization()
        assert obj.__version__ == "1.0.0"
        assert obj.stabilization_id.startswith("CCF-ACS-")
        assert obj.instability_sources == []
        assert obj.stabilization_actions == 0
        assert obj.stability_achieved == 0.0
        assert obj.stabilization_success is False


class TestContinuumFabricReportSchema:
    def test_all_defaults(self) -> None:
        obj = ContinuumFabricReport()
        assert obj.__version__ == "1.0.0"
        assert obj.report_id.startswith("CCF-")
        assert obj.overall_continuum_score == 0.0
        assert obj.summary == ""
        assert obj.recursive_cognition is None
        assert obj.meta_reasoning is None
        assert obj.long_horizon_memory is None
        assert obj.cognition_topology is None
        assert obj.semantic_inheritance is None
        assert obj.multi_gen_synthesis is None
        assert obj.cognition_stabilization is None

    def test_custom_values(self) -> None:
        rc = RecursiveCognitionContinuum(recursion_depth=5)
        obj = ContinuumFabricReport(
            recursive_cognition=rc,
            overall_continuum_score=0.85,
            summary="All systems nominal.",
        )
        assert obj.recursive_cognition is not None
        assert obj.recursive_cognition.recursion_depth == 5
        assert obj.overall_continuum_score == 0.85
        assert obj.summary == "All systems nominal."


# ==============================================================================
# Component / builder tests (7 components x ~2 tests = 14)
# ==============================================================================


class TestRecursiveCognitionContinuumBuilder:
    def test_process_defaults(self) -> None:
        builder = RecursiveCognitionContinuumBuilder()
        result = builder.process()
        assert result["recursion_depth"] == 0
        assert result["self_reference_loops"] == 0
        assert "continuum_id" in result
        assert result["continuum_id"].startswith("CCF-RCC-")

    def test_process_with_data_and_to_schema(self) -> None:
        builder = RecursiveCognitionContinuumBuilder({"recursion_depth": 42, "self_reference_loops": 7})
        result = builder.process()
        schema = builder.to_schema(result)
        assert isinstance(schema, RecursiveCognitionContinuum)
        assert schema.recursion_depth == 42
        assert schema.self_reference_loops == 7
        assert 0.0 <= schema.recursion_stability <= 1.0
        assert 0.0 <= schema.continuum_coherence <= 1.0


class TestMetaReasoningPersistenceEngine:
    def test_process_defaults(self) -> None:
        engine = MetaReasoningPersistenceEngine()
        result = engine.process()
        assert result["reasoning_chain_length"] == 0
        assert result["persistence_id"].startswith("CCF-MRP-")

    def test_process_with_data_and_to_schema(self) -> None:
        engine = MetaReasoningPersistenceEngine({"reasoning_chain_length": 500, "reasoning_decay_rate": 0.05})
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, MetaReasoningPersistence)
        assert schema.reasoning_chain_length == 500
        assert schema.reasoning_decay_rate == 0.05


class TestLongHorizonIntelligenceMemoryEngine:
    def test_process_defaults(self) -> None:
        engine = LongHorizonIntelligenceMemoryEngine()
        result = engine.process()
        assert result["memory_span_years"] == 0.0
        assert result["memory_id"].startswith("CCF-LHM-")

    def test_process_with_data_and_to_schema(self) -> None:
        engine = LongHorizonIntelligenceMemoryEngine({"memory_span_years": 10.5, "retrieval_accuracy": 0.92})
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, LongHorizonIntelligenceMemory)
        assert schema.memory_span_years == 10.5
        assert schema.retrieval_accuracy == 0.92
        assert 0.0 <= schema.memory_integrity <= 1.0

    def test_sha256_integrity_changes_with_input(self) -> None:
        engine_a = LongHorizonIntelligenceMemoryEngine({"memory_span_years": 1.0})
        result_a = engine_a.process()
        engine_b = LongHorizonIntelligenceMemoryEngine({"memory_span_years": 999.0})
        result_b = engine_b.process()
        assert result_a["memory_integrity"] != result_b["memory_integrity"]


class TestCognitionContinuityTopologyBuilder:
    def test_process_defaults(self) -> None:
        builder = CognitionContinuityTopologyBuilder()
        result = builder.process()
        assert len(result["cognitive_nodes"]) == 3
        assert len(result["continuity_edges"]) == 3
        assert result["topology_id"].startswith("CCF-CCT-")

    def test_process_with_data_and_to_schema(self) -> None:
        builder = CognitionContinuityTopologyBuilder({"nodes": ["A", "B", "C", "D"]})
        result = builder.process()
        schema = builder.to_schema(result)
        assert isinstance(schema, CognitionContinuityTopology)
        assert len(schema.cognitive_nodes) == 4
        assert schema.continuity_path_count == 4


class TestSemanticCivilizationInheritancePropagator:
    def test_process_defaults(self) -> None:
        propagator = SemanticCivilizationInheritancePropagator()
        result = propagator.process()
        assert result["source_civilization"] == "unknown"
        assert len(result["inherited_semantics"]) == 1
        assert result["inheritance_id"].startswith("CCF-SCI-")

    def test_process_with_data_and_to_schema(self) -> None:
        propagator = SemanticCivilizationInheritancePropagator({
            "source_civilization": "Ancient Greece",
            "semantics": ["logic", "mathematics", "philosophy"],
            "semantic_drift": 0.03,
        })
        result = propagator.process()
        schema = propagator.to_schema(result)
        assert isinstance(schema, SemanticCivilizationInheritance)
        assert schema.source_civilization == "Ancient Greece"
        assert len(schema.inherited_semantics) == 3
        assert schema.semantic_drift == 0.03


class TestMultiGenerationalCognitionSynthesisEngine:
    def test_process_defaults(self) -> None:
        engine = MultiGenerationalCognitionSynthesisEngine()
        result = engine.process()
        assert result["generations_merged"] == 0
        assert len(result["cross_generation_insights"]) == 1
        assert result["synthesis_id"].startswith("CCF-MGS-")

    def test_process_with_data_and_to_schema(self) -> None:
        engine = MultiGenerationalCognitionSynthesisEngine({
            "generations_merged": 20,
            "insights": ["insight-alpha", "insight-beta"],
        })
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, MultiGenerationalCognitionSynthesis)
        assert schema.generations_merged == 20
        assert len(schema.cross_generation_insights) == 2
        assert schema.synthesis_quality > 0.0


class TestAutonomousCognitionStabilizer:
    def test_process_defaults(self) -> None:
        stabilizer = AutonomousCognitionStabilizer()
        result = stabilizer.process()
        assert len(result["instability_sources"]) == 1
        assert result["stabilization_id"].startswith("CCF-ACS-")

    def test_process_with_data_and_to_schema(self) -> None:
        stabilizer = AutonomousCognitionStabilizer({
            "sources": ["drift", "noise", "bias"],
            "stabilization_actions": 5,
        })
        result = stabilizer.process()
        schema = stabilizer.to_schema(result)
        assert isinstance(schema, AutonomousCognitionStabilization)
        assert len(schema.instability_sources) == 3
        assert schema.stabilization_actions == 5
        assert isinstance(schema.stabilization_success, bool)


# ==============================================================================
# Engine tests (4 tests)
# ==============================================================================


class TestContinuumFabricEngine:
    def setup_method(self) -> None:
        ContinuumFabricEngine.reset_instance()

    def teardown_method(self) -> None:
        ContinuumFabricEngine.reset_instance()

    def test_singleton_returns_same_instance(self) -> None:
        e1 = ContinuumFabricEngine()
        e2 = ContinuumFabricEngine()
        assert e1 is e2

    def test_reset_instance_creates_new_engine(self) -> None:
        e1 = ContinuumFabricEngine()
        ContinuumFabricEngine.reset_instance()
        e2 = ContinuumFabricEngine()
        assert e1 is not e2

    def test_thread_safety_singleton(self) -> None:
        instances: list[ContinuumFabricEngine] = []

        def fetch_instance() -> None:
            instances.append(ContinuumFabricEngine())

        threads = [threading.Thread(target=fetch_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_assess_empty_data(self) -> None:
        ContinuumFabricEngine.reset_instance()
        engine = ContinuumFabricEngine()
        report = engine.assess()
        assert isinstance(report, ContinuumFabricReport)
        assert report.report_id.startswith("CCF-")
        assert report.recursive_cognition is not None
        assert report.meta_reasoning is not None
        assert report.long_horizon_memory is not None
        assert report.cognition_topology is not None
        assert report.semantic_inheritance is not None
        assert report.multi_gen_synthesis is not None
        assert report.cognition_stabilization is not None
        assert 0.0 <= report.overall_continuum_score <= 1.0
        assert len(report.summary) > 0

    def test_assess_with_partial_data(self) -> None:
        ContinuumFabricEngine.reset_instance()
        engine = ContinuumFabricEngine()
        data = {
            "recursive_cognition": {"recursion_depth": 10},
            "meta_reasoning": {"reasoning_chain_length": 100},
        }
        report = engine.assess(data)
        assert isinstance(report, ContinuumFabricReport)
        assert report.recursive_cognition.recursion_depth == 10
        assert report.meta_reasoning.reasoning_chain_length == 100
        assert report.long_horizon_memory is not None

    def test_assess_full_data_produces_valid_ids(self) -> None:
        ContinuumFabricEngine.reset_instance()
        engine = ContinuumFabricEngine()
        data = {
            "recursive_cognition": {"recursion_depth": 3},
            "meta_reasoning": {"reasoning_chain_length": 200},
            "long_horizon_memory": {"memory_span_years": 5.0},
            "cognition_topology": {"nodes": ["X", "Y"]},
            "semantic_inheritance": {"source_civilization": "Rome"},
            "multi_gen_synthesis": {"generations_merged": 8},
            "cognition_stabilization": {"sources": ["a"], "stabilization_actions": 3},
        }
        report = engine.assess(data)
        assert report.recursive_cognition.continuum_id.startswith("CCF-RCC-")
        assert report.meta_reasoning.persistence_id.startswith("CCF-MRP-")
        assert report.long_horizon_memory.memory_id.startswith("CCF-LHM-")
        assert report.cognition_topology.topology_id.startswith("CCF-CCT-")
        assert report.semantic_inheritance.inheritance_id.startswith("CCF-SCI-")
        assert report.multi_gen_synthesis.synthesis_id.startswith("CCF-MGS-")
        assert report.cognition_stabilization.stabilization_id.startswith("CCF-ACS-")


# ==============================================================================
# Reporter tests (3 tests)
# ==============================================================================


class TestContinuumFabricReporter:
    def _make_sample_report(self) -> ContinuumFabricReport:
        ContinuumFabricEngine.reset_instance()
        engine = ContinuumFabricEngine()
        return engine.assess({
            "recursive_cognition": {"recursion_depth": 7},
            "meta_reasoning": {"reasoning_chain_length": 150},
        })

    def test_export_json_creates_file(self) -> None:
        report = self._make_sample_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumFabricReporter(tmpdir)
            filepath = reporter.export_json(report)
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            assert data["report_id"] == report.report_id
            assert "overall_continuum_score" in data

    def test_export_markdown_creates_file(self) -> None:
        report = self._make_sample_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumFabricReporter(tmpdir)
            filepath = reporter.export_markdown(report)
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as fh:
                content = fh.read()
            assert "# Continuum Fabric Assessment Report" in content
            assert report.report_id in content
            assert "## Summary" in content

    def test_export_html_creates_file(self) -> None:
        report = self._make_sample_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumFabricReporter(tmpdir)
            filepath = reporter.export_html(report)
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as fh:
                content = fh.read()
            assert "<!DOCTYPE html>" in content
            assert report.report_id in content
            assert "</html>" in content

    def test_reporter_creates_output_dir_if_missing(self) -> None:
        report = self._make_sample_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            nested = os.path.join(tmpdir, "nested", "path")
            reporter = ContinuumFabricReporter(nested)
            filepath = reporter.export_json(report)
            assert os.path.isfile(filepath)
