"""tests/unit/test_meta_continuum.py — tests for Phase 10 meta-continuum subpackage"""

from __future__ import annotations

import json
import os
import tempfile
import threading

import pytest

from cognition.meta_continuum.schemas import (
    RecursiveMetaCognitionFabric,
    CivilizationSemanticContinuity,
    LongHorizonReasoningInheritance,
    CognitionTranscendenceTopology,
    AutonomousCognitionPersistence,
    IntelligenceLineageSynthesis,
    MetaMemoryStabilization,
    MetaContinuumReport,
)
from cognition.meta_continuum.recursive_meta_cognition import RecursiveMetaCognitionFabricBuilder
from cognition.meta_continuum.semantic_continuity import CivilizationSemanticContinuityEngine
from cognition.meta_continuum.long_horizon_reasoning import LongHorizonReasoningInheritanceEngine
from cognition.meta_continuum.cognition_transcendence import CognitionTranscendenceTopologyBuilder
from cognition.meta_continuum.autonomous_persistence import AutonomousCognitionPersistenceEngine
from cognition.meta_continuum.intelligence_lineage import IntelligenceLineageSynthesisEngine
from cognition.meta_continuum.meta_memory_stabilizer import MetaMemoryStabilizer
from cognition.meta_continuum.engine import MetaContinuumEngine
from cognition.meta_continuum.reporter import MetaContinuumReporter


# ---------------------------------------------------------------------------
# Schema tests (8+ tests)
# ---------------------------------------------------------------------------

class TestSchemas:
    """Tests for all 8 Pydantic v2 schema models."""

    def test_recursive_meta_cognition_fabric_defaults(self):
        s = RecursiveMetaCognitionFabric()
        assert s.fabric_id.startswith("CMC-RMCF-")
        assert s.recursion_layers == 0
        assert s.self_reference_depth == 0
        assert s.meta_cognition_coherence == 0.0
        assert s.fabric_stability == 0.0
        assert s.__version__ == "1.0.0"

    def test_recursive_meta_cognition_fabric_custom(self):
        s = RecursiveMetaCognitionFabric(
            fabric_id="CMC-RMCF-custom",
            recursion_layers=5,
            self_reference_depth=3,
            meta_cognition_coherence=0.8,
            fabric_stability=0.7,
        )
        assert s.recursion_layers == 5
        assert s.meta_cognition_coherence == 0.8

    def test_civilization_semantic_continuity_defaults(self):
        s = CivilizationSemanticContinuity()
        assert s.continuity_id.startswith("CMC-CSC-")
        assert s.semantic_domains == []
        assert s.cross_domain_mappings == 0
        assert s.semantic_coherence == 0.0
        assert s.continuity_preservation == 0.0

    def test_long_horizon_reasoning_inheritance_defaults(self):
        s = LongHorizonReasoningInheritance()
        assert s.inheritance_id.startswith("CMC-LHRI-")
        assert s.reasoning_lineage == []
        assert s.horizon_depth == 0
        assert s.cross_temporal_consistency == 0.0

    def test_cognition_transcendence_topology_defaults(self):
        s = CognitionTranscendenceTopology()
        assert s.topology_id.startswith("CMC-CTT-")
        assert s.transcendence_nodes == []
        assert s.transcendence_edges == []
        assert s.topology_complexity == 0.0

    def test_autonomous_cognition_persistence_defaults(self):
        s = AutonomousCognitionPersistence()
        assert s.persistence_id.startswith("CMC-ACP-")
        assert s.persistence_duration_cycles == 0
        assert s.cognition_fidelity == 0.0
        assert s.degradation_rate == 0.0
        assert s.persistence_health == 0.0

    def test_intelligence_lineage_synthesis_defaults(self):
        s = IntelligenceLineageSynthesis()
        assert s.synthesis_id.startswith("CMC-ILS-")
        assert s.source_intelligences == []
        assert s.synthesized_insights == []
        assert s.synthesis_confidence == 0.0
        assert s.lineage_coverage == 0.0

    def test_meta_memory_stabilization_defaults(self):
        s = MetaMemoryStabilization()
        assert s.stabilization_id.startswith("CMC-MMS-")
        assert s.memory_fragments == []
        assert s.stabilization_cycles == 0
        assert s.memory_integrity == 0.0
        assert s.stabilization_success is False

    def test_meta_continuum_report_empty(self):
        r = MetaContinuumReport()
        assert r.report_id.startswith("CMC-")
        assert r.generated_at is not None
        assert r.overall_meta_continuum_score == 0.0
        assert r.summary == ""
        assert r.recursive_meta_cognition is None
        assert r.semantic_continuity is None
        assert r.long_horizon_reasoning is None
        assert r.cognition_transcendence is None
        assert r.autonomous_persistence is None
        assert r.intelligence_lineage is None
        assert r.meta_memory_stabilization is None

    def test_meta_continuum_report_mutable_default_safety(self):
        r1 = MetaContinuumReport()
        r2 = MetaContinuumReport()
        assert r1.report_id != r2.report_id


# ---------------------------------------------------------------------------
# RecursiveMetaCognitionFabricBuilder tests (2-3 tests)
# ---------------------------------------------------------------------------

class TestRecursiveMetaCognitionFabricBuilder:
    """Tests for the RecursiveMetaCognitionFabricBuilder component."""

    def test_process_empty(self):
        builder = RecursiveMetaCognitionFabricBuilder()
        result = builder.process()
        assert result["recursion_layers"] == 0
        assert result["self_reference_depth"] == 0
        assert 0.0 <= result["meta_cognition_coherence"] <= 1.0
        assert 0.0 <= result["fabric_stability"] <= 1.0

    def test_process_with_data(self):
        builder = RecursiveMetaCognitionFabricBuilder()
        result = builder.process({"recursion_layers": 10, "self_reference_depth": 5})
        assert result["recursion_layers"] == 10
        assert result["self_reference_depth"] == 5
        assert result["meta_cognition_coherence"] < 1.0

    def test_to_schema(self):
        builder = RecursiveMetaCognitionFabricBuilder()
        result = builder.process({"recursion_layers": 3})
        schema = builder.to_schema(result)
        assert isinstance(schema, RecursiveMetaCognitionFabric)
        assert schema.recursion_layers == 3
        assert schema.fabric_id.startswith("CMC-RMCF-")


# ---------------------------------------------------------------------------
# CivilizationSemanticContinuityEngine tests (2-3 tests)
# ---------------------------------------------------------------------------

class TestCivilizationSemanticContinuityEngine:
    """Tests for the CivilizationSemanticContinuityEngine component."""

    def test_process_empty(self):
        engine = CivilizationSemanticContinuityEngine()
        result = engine.process()
        assert "default-domain-0" in result["semantic_domains"]
        assert result["cross_domain_mappings"] >= 0
        assert 0.0 <= result["semantic_coherence"] <= 1.0
        assert 0.0 <= result["continuity_preservation"] <= 1.0

    def test_process_with_domains(self):
        engine = CivilizationSemanticContinuityEngine()
        result = engine.process({
            "semantic_domains": ["philosophy", "science", "art"],
            "cross_domain_mappings": 3,
        })
        assert len(result["semantic_domains"]) == 3
        assert result["cross_domain_mappings"] == 3

    def test_to_schema(self):
        engine = CivilizationSemanticContinuityEngine()
        result = engine.process({"semantic_domains": ["math", "physics"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, CivilizationSemanticContinuity)
        assert len(schema.semantic_domains) == 2


# ---------------------------------------------------------------------------
# LongHorizonReasoningInheritanceEngine tests (2-3 tests)
# ---------------------------------------------------------------------------

class TestLongHorizonReasoningInheritanceEngine:
    """Tests for the LongHorizonReasoningInheritanceEngine component."""

    def test_process_empty(self):
        engine = LongHorizonReasoningInheritanceEngine()
        result = engine.process()
        assert "default-reasoning-0" in result["reasoning_lineage"]
        assert result["horizon_depth"] == 1
        assert 0.0 <= result["inheritance_coherence"] <= 1.0
        assert 0.0 <= result["cross_temporal_consistency"] <= 1.0

    def test_process_with_lineage(self):
        engine = LongHorizonReasoningInheritanceEngine()
        result = engine.process({
            "reasoning_lineage": ["inductive", "deductive", "abductive"],
            "horizon_depth": 5,
        })
        assert len(result["reasoning_lineage"]) == 3
        assert result["horizon_depth"] == 5

    def test_to_schema(self):
        engine = LongHorizonReasoningInheritanceEngine()
        result = engine.process({"reasoning_lineage": ["analogical"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, LongHorizonReasoningInheritance)
        assert "analogical" in schema.reasoning_lineage


# ---------------------------------------------------------------------------
# CognitionTranscendenceTopologyBuilder tests (2-3 tests)
# ---------------------------------------------------------------------------

class TestCognitionTranscendenceTopologyBuilder:
    """Tests for the CognitionTranscendenceTopologyBuilder component."""

    def test_process_empty(self):
        builder = CognitionTranscendenceTopologyBuilder()
        result = builder.process()
        assert "default-node-0" in result["transcendence_nodes"]
        assert "default-edge-0" in result["transcendence_edges"]
        assert 0.0 <= result["topology_complexity"] <= 1.0

    def test_process_with_topology(self):
        builder = CognitionTranscendenceTopologyBuilder()
        result = builder.process({
            "transcendence_nodes": ["n1", "n2", "n3", "n4"],
            "transcendence_edges": ["e1", "e2", "e3"],
            "transcendence_path_count": 5,
        })
        assert len(result["transcendence_nodes"]) == 4
        assert len(result["transcendence_edges"]) == 3
        assert result["transcendence_path_count"] == 5

    def test_to_schema(self):
        builder = CognitionTranscendenceTopologyBuilder()
        result = builder.process({"transcendence_nodes": ["a", "b"]})
        schema = builder.to_schema(result)
        assert isinstance(schema, CognitionTranscendenceTopology)
        assert len(schema.transcendence_nodes) == 2


# ---------------------------------------------------------------------------
# AutonomousCognitionPersistenceEngine tests (2-3 tests)
# ---------------------------------------------------------------------------

class TestAutonomousCognitionPersistenceEngine:
    """Tests for the AutonomousCognitionPersistenceEngine component."""

    def test_process_empty(self):
        engine = AutonomousCognitionPersistenceEngine()
        result = engine.process()
        assert result["persistence_duration_cycles"] == 1
        assert result["cognition_fidelity"] == 0.95
        assert 0.0 <= result["degradation_rate"] <= 1.0
        assert 0.0 <= result["persistence_health"] <= 1.0

    def test_process_with_data(self):
        engine = AutonomousCognitionPersistenceEngine()
        result = engine.process({
            "persistence_duration_cycles": 10,
            "cognition_fidelity": 0.8,
            "degradation_rate": 0.05,
        })
        assert result["persistence_duration_cycles"] == 10
        assert result["cognition_fidelity"] == 0.8
        assert result["degradation_rate"] == 0.05

    def test_to_schema(self):
        engine = AutonomousCognitionPersistenceEngine()
        result = engine.process({"persistence_duration_cycles": 5})
        schema = engine.to_schema(result)
        assert isinstance(schema, AutonomousCognitionPersistence)
        assert schema.persistence_duration_cycles == 5


# ---------------------------------------------------------------------------
# IntelligenceLineageSynthesisEngine tests (2-3 tests)
# ---------------------------------------------------------------------------

class TestIntelligenceLineageSynthesisEngine:
    """Tests for the IntelligenceLineageSynthesisEngine component."""

    def test_process_empty(self):
        engine = IntelligenceLineageSynthesisEngine()
        result = engine.process()
        assert "default-intelligence-0" in result["source_intelligences"]
        assert "default-insight-0" in result["synthesized_insights"]
        assert 0.0 <= result["synthesis_confidence"] <= 1.0
        assert 0.0 <= result["lineage_coverage"] <= 1.0

    def test_process_with_data(self):
        engine = IntelligenceLineageSynthesisEngine()
        result = engine.process({
            "source_intelligences": ["human", "artificial", "hybrid"],
            "synthesized_insights": ["insight1", "insight2"],
        })
        assert len(result["source_intelligences"]) == 3
        assert len(result["synthesized_insights"]) == 2

    def test_to_schema(self):
        engine = IntelligenceLineageSynthesisEngine()
        result = engine.process({"source_intelligences": ["ai"], "synthesized_insights": ["s1"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, IntelligenceLineageSynthesis)
        assert len(schema.source_intelligences) == 1


# ---------------------------------------------------------------------------
# MetaMemoryStabilizer tests (2-3 tests)
# ---------------------------------------------------------------------------

class TestMetaMemoryStabilizer:
    """Tests for the MetaMemoryStabilizer component."""

    def test_process_empty(self):
        stabilizer = MetaMemoryStabilizer()
        result = stabilizer.process()
        assert "default-fragment-0" in result["memory_fragments"]
        assert result["stabilization_cycles"] == 1
        assert 0.0 <= result["memory_integrity"] <= 1.0
        assert isinstance(result["stabilization_success"], bool)

    def test_process_with_data(self):
        stabilizer = MetaMemoryStabilizer()
        result = stabilizer.process({
            "memory_fragments": ["f1", "f2", "f3"],
            "stabilization_cycles": 10,
        })
        assert len(result["memory_fragments"]) == 3
        assert result["stabilization_cycles"] == 10
        assert result["stabilization_success"] is True

    def test_to_schema(self):
        stabilizer = MetaMemoryStabilizer()
        result = stabilizer.process({"memory_fragments": ["frag-a"], "stabilization_cycles": 1})
        schema = stabilizer.to_schema(result)
        assert isinstance(schema, MetaMemoryStabilization)
        assert schema.memory_integrity > 0.0


# ---------------------------------------------------------------------------
# MetaContinuumEngine tests (singleton, thread safety, assess)
# ---------------------------------------------------------------------------

class TestMetaContinuumEngine:
    """Tests for the MetaContinuumEngine singleton."""

    def setup_method(self):
        MetaContinuumEngine.reset_instance()

    def teardown_method(self):
        MetaContinuumEngine.reset_instance()

    def test_singleton_same_instance(self):
        e1 = MetaContinuumEngine()
        e2 = MetaContinuumEngine()
        assert e1 is e2

    def test_singleton_thread_safety(self):
        instances = []
        lock = threading.Lock()

        def create_instance():
            e = MetaContinuumEngine()
            with lock:
                instances.append(id(e))

        threads = [threading.Thread(target=create_instance) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(set(instances)) == 1

    def test_reset_instance(self):
        e1 = MetaContinuumEngine()
        MetaContinuumEngine.reset_instance()
        e2 = MetaContinuumEngine()
        assert e1 is not e2

    def test_assess_empty(self):
        e = MetaContinuumEngine()
        report = e.assess()
        assert isinstance(report, MetaContinuumReport)
        assert report.recursive_meta_cognition is not None
        assert report.semantic_continuity is not None
        assert report.long_horizon_reasoning is not None
        assert report.cognition_transcendence is not None
        assert report.autonomous_persistence is not None
        assert report.intelligence_lineage is not None
        assert report.meta_memory_stabilization is not None
        assert 0.0 <= report.overall_meta_continuum_score <= 1.0
        assert len(report.summary) > 0

    def test_assess_with_data(self):
        e = MetaContinuumEngine()
        report = e.assess({
            "recursive_meta_cognition": {"recursion_layers": 5, "self_reference_depth": 2},
            "semantic_continuity": {"semantic_domains": ["logic", "ethics", "aesthetics"]},
            "meta_memory_stabilization": {"memory_fragments": ["f1", "f2"], "stabilization_cycles": 5},
        })
        assert isinstance(report, MetaContinuumReport)
        assert report.recursive_meta_cognition.recursion_layers == 5
        assert len(report.semantic_continuity.semantic_domains) == 3
        assert report.meta_memory_stabilization.stabilization_cycles == 5

    def test_assess_full(self):
        e = MetaContinuumEngine()
        report = e.assess({
            "recursive_meta_cognition": {"recursion_layers": 3},
            "semantic_continuity": {"semantic_domains": ["a", "b"]},
            "long_horizon_reasoning": {"reasoning_lineage": ["r1", "r2"]},
            "cognition_transcendence": {"transcendence_nodes": ["n1"], "transcendence_edges": ["e1"]},
            "autonomous_persistence": {"persistence_duration_cycles": 7},
            "intelligence_lineage": {"source_intelligences": ["i1"]},
            "meta_memory_stabilization": {"memory_fragments": ["f1"]},
        })
        assert report.overall_meta_continuum_score > 0.0
        assert report.report_id.startswith("CMC-")


# ---------------------------------------------------------------------------
# MetaContinuumReporter tests (JSON, MD, HTML)
# ---------------------------------------------------------------------------

class TestMetaContinuumReporter:
    """Tests for the MetaContinuumReporter."""

    def setup_method(self):
        self._tmpdir = tempfile.mkdtemp()
        self._reporter = MetaContinuumReporter(output_dir=self._tmpdir)
        MetaContinuumEngine.reset_instance()
        self._engine = MetaContinuumEngine()
        self._report = self._engine.assess({
            "recursive_meta_cognition": {"recursion_layers": 4},
            "semantic_continuity": {"semantic_domains": ["science", "humanities"]},
        })

    def teardown_method(self):
        MetaContinuumEngine.reset_instance()
        import shutil
        if os.path.exists(self._tmpdir):
            shutil.rmtree(self._tmpdir, ignore_errors=True)

    def test_export_json_creates_file(self):
        filepath = self._reporter.export_json(self._report)
        assert os.path.isfile(filepath)
        assert filepath.endswith(".json")

    def test_export_json_content(self):
        filepath = self._reporter.export_json(self._report)
        with open(filepath, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        assert data["report_id"].startswith("CMC-")
        assert "overall_meta_continuum_score" in data
        assert data["recursive_meta_cognition"] is not None

    def test_export_markdown_creates_file(self):
        filepath = self._reporter.export_markdown(self._report)
        assert os.path.isfile(filepath)
        assert filepath.endswith(".md")

    def test_export_markdown_content(self):
        filepath = self._reporter.export_markdown(self._report)
        with open(filepath, "r", encoding="utf-8") as fh:
            content = fh.read()
        assert "# Meta Continuum Assessment Report" in content
        assert "Recursive Meta-Cognition Fabric" in content
        assert "Civilization Semantic Continuity" in content
        assert self._report.report_id in content

    def test_export_html_creates_file(self):
        filepath = self._reporter.export_html(self._report)
        assert os.path.isfile(filepath)
        assert filepath.endswith(".html")

    def test_export_html_content(self):
        filepath = self._reporter.export_html(self._report)
        with open(filepath, "r", encoding="utf-8") as fh:
            content = fh.read()
        assert "<!DOCTYPE html>" in content
        assert "Meta Continuum Assessment Report" in content
        assert self._report.report_id in content
        assert "Recursive Meta-Cognition Fabric" in content

    def test_creates_output_directory(self):
        import tempfile
        new_dir = os.path.join(tempfile.mkdtemp(), "nested", "output")
        reporter = MetaContinuumReporter(output_dir=new_dir)
        assert os.path.isdir(new_dir)
        import shutil
        shutil.rmtree(os.path.dirname(new_dir), ignore_errors=True)

    def test_report_id_prefix(self):
        assert self._report.report_id.startswith("CMC-")

    def test_all_schema_versions(self):
        assert self._report.recursive_meta_cognition.__version__ == "1.0.0"
        assert self._report.semantic_continuity.__version__ == "1.0.0"
        assert self._report.long_horizon_reasoning.__version__ == "1.0.0"
        assert self._report.cognition_transcendence.__version__ == "1.0.0"
        assert self._report.autonomous_persistence.__version__ == "1.0.0"
        assert self._report.intelligence_lineage.__version__ == "1.0.0"
        assert self._report.meta_memory_stabilization.__version__ == "1.0.0"
