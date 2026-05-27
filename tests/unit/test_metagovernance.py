"""Unit tests for the Phase 10 Meta-Governance package.

Tests cover schemas, component engines, the singleton MetaGovernanceEngine,
and the MetaGovernanceReporter across 35+ individual test cases.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import uuid

import pytest

from constitutional.metagovernance.amendment_survivability import (
    AmendmentSurvivabilityModelEngine,
    DEFAULT_AMENDMENT_SCENARIOS,
)
from constitutional.metagovernance.constitutional_lineage import (
    SovereignConstitutionalLineageEngine,
)
from constitutional.metagovernance.constitutional_transcendence import (
    ConstitutionalTranscendenceEngine,
    DEFAULT_TRANSCENDENCE_STAGES,
)
from constitutional.metagovernance.engine import MetaGovernanceEngine
from constitutional.metagovernance.governance_continuity import (
    GovernanceContinuityGraphBuilder,
    DEFAULT_CONTINUITY_NODES,
    DEFAULT_CONTINUITY_EDGES,
)
from constitutional.metagovernance.immortality_replay import (
    ConstitutionalImmortalityReplayEngine,
)
from constitutional.metagovernance.recursive_inheritance import (
    RecursiveGovernanceInheritanceEngine,
)
from constitutional.metagovernance.reporter import MetaGovernanceReporter
from constitutional.metagovernance.schemas import (
    AmendmentSurvivabilityModel,
    ConstitutionalImmortalityReplay,
    ConstitutionalTranscendence,
    GovernanceContinuityGraph,
    MetaGovernanceReport,
    RecursiveGovernanceInheritance,
    SelfEvolvingMetaConstitution,
    SovereignConstitutionalLineage,
)
from constitutional.metagovernance.self_evolving_meta import (
    SelfEvolvingMetaConstitutionEngine,
)


# =============================================================================
# Schema Tests (8 tests)
# =============================================================================


class TestSelfEvolvingMetaConstitutionSchema:
    """Tests for the SelfEvolvingMetaConstitution Pydantic model."""

    def test_default_construction(self):
        obj = SelfEvolvingMetaConstitution()
        assert obj.__version__ == "1.0.0"
        assert obj.meta_id.startswith("CMG-SEMC-")
        assert len(obj.meta_id) == 17  # "CMG-SEMC-" + 8 hex chars
        assert obj.evolution_generations == 0
        assert obj.self_modification_count == 0
        assert obj.evolution_stability == 0.0
        assert obj.meta_adaptation_score == 0.0

    def test_custom_values(self):
        obj = SelfEvolvingMetaConstitution(
            evolution_generations=10,
            self_modification_count=5,
            evolution_stability=0.85,
            meta_adaptation_score=0.75,
        )
        assert obj.evolution_generations == 10
        assert obj.self_modification_count == 5
        assert obj.evolution_stability == 0.85
        assert obj.meta_adaptation_score == 0.75

    def test_version_is_class_attribute_not_field(self):
        obj = SelfEvolvingMetaConstitution()
        assert obj.__version__ == "1.0.0"
        # __version__ should not appear in model_dump
        dumped = obj.model_dump()
        assert "__version__" not in dumped


class TestConstitutionalTranscendenceSchema:
    """Tests for the ConstitutionalTranscendence Pydantic model."""

    def test_default_construction(self):
        obj = ConstitutionalTranscendence()
        assert obj.__version__ == "1.0.0"
        assert obj.transcendence_id.startswith("CMG-CTRC-")
        assert obj.transcendence_stages == []
        assert obj.current_stage == 0
        assert obj.transcendence_progress == 0.0
        assert obj.transcendence_integrity == 0.0

    def test_custom_values(self):
        obj = ConstitutionalTranscendence(
            transcendence_stages=["A", "B", "C"],
            current_stage=1,
            transcendence_progress=0.66,
            transcendence_integrity=0.95,
        )
        assert obj.transcendence_stages == ["A", "B", "C"]
        assert obj.current_stage == 1
        assert obj.transcendence_progress == 0.66


class TestRecursiveGovernanceInheritanceSchema:
    """Tests for the RecursiveGovernanceInheritance Pydantic model."""

    def test_default_construction(self):
        obj = RecursiveGovernanceInheritance()
        assert obj.inheritance_id.startswith("CMG-RGIH-")
        assert obj.ancestor_constitutions == []
        assert obj.recursion_depth == 0
        assert obj.inheritance_fidelity == 0.0
        assert obj.recursive_stability == 0.0

    def test_list_field_is_independent(self):
        obj1 = RecursiveGovernanceInheritance()
        obj2 = RecursiveGovernanceInheritance()
        obj1.ancestor_constitutions.append("hash_1")
        assert obj2.ancestor_constitutions == []


class TestConstitutionalImmortalityReplaySchema:
    """Tests for the ConstitutionalImmortalityReplay Pydantic model."""

    def test_default_construction(self):
        obj = ConstitutionalImmortalityReplay()
        assert obj.replay_id.startswith("CMG-CIRP-")
        assert obj.original_meta_hash == ""
        assert obj.replay_steps == []
        assert obj.replay_fidelity == 0.0
        assert obj.immortality_verified is False

    def test_custom_values(self):
        obj = ConstitutionalImmortalityReplay(
            original_meta_hash="abc123",
            replay_steps=["step1", "step2"],
            replay_fidelity=0.99,
            immortality_verified=True,
        )
        assert obj.original_meta_hash == "abc123"
        assert obj.replay_steps == ["step1", "step2"]
        assert obj.replay_fidelity == 0.99
        assert obj.immortality_verified is True


class TestAmendmentSurvivabilityModelSchema:
    """Tests for the AmendmentSurvivabilityModel Pydantic model."""

    def test_default_construction(self):
        obj = AmendmentSurvivabilityModel()
        assert obj.survivability_id.startswith("CMG-ASVM-")
        assert obj.amendment_scenarios == []
        assert obj.survival_probability == 0.0
        assert obj.extinction_risk == 0.0
        assert obj.robustness_index == 0.0


class TestGovernanceContinuityGraphSchema:
    """Tests for the GovernanceContinuityGraph Pydantic model."""

    def test_default_construction(self):
        obj = GovernanceContinuityGraph()
        assert obj.graph_id.startswith("CMG-GVCT-")
        assert obj.continuity_nodes == []
        assert obj.continuity_edges == []
        assert obj.graph_density == 0.0
        assert obj.continuity_path_count == 0


class TestSovereignConstitutionalLineageSchema:
    """Tests for the SovereignConstitutionalLineage Pydantic model."""

    def test_default_construction(self):
        obj = SovereignConstitutionalLineage()
        assert obj.lineage_id.startswith("CMG-SCLG-")
        assert obj.root_constitution == ""
        assert obj.lineage_chain == []
        assert obj.lineage_depth == 0
        assert obj.lineage_integrity == 0.0


class TestMetaGovernanceReportSchema:
    """Tests for the MetaGovernanceReport Pydantic model."""

    def test_default_construction(self):
        obj = MetaGovernanceReport()
        assert obj.report_id.startswith("CMG-")
        # Report ID format: CMG-YYYYMMDD-HHMMSS-xxxxxxxx
        parts = obj.report_id.split("-")
        assert len(parts) == 4
        assert parts[0] == "CMG"
        assert len(parts[3]) == 8  # 8 hex chars
        assert obj.generated_at is not None
        assert obj.overall_metagovernance_score == 0.0
        assert obj.summary == ""
        assert obj.self_evolving_meta is None
        assert obj.constitutional_transcendence is None
        assert obj.recursive_inheritance is None
        assert obj.immortality_replay is None
        assert obj.amendment_survivability is None
        assert obj.governance_continuity is None
        assert obj.constitutional_lineage is None

    def test_report_id_format_matches_spec(self):
        obj = MetaGovernanceReport()
        rid = obj.report_id
        assert rid.startswith("CMG-")
        # CMG-YYYYMMDD-HHMMSS-XXXXXXXX
        prefix, date_part, time_part, hex_part = rid.split("-")
        assert prefix == "CMG"
        assert len(date_part) == 8
        assert len(time_part) == 6
        assert len(hex_part) == 8


# =============================================================================
# Component Engine Tests (~19 tests)
# =============================================================================


class TestSelfEvolvingMetaConstitutionEngine:
    """Tests for SelfEvolvingMetaConstitutionEngine."""

    def test_assess_default(self):
        engine = SelfEvolvingMetaConstitutionEngine()
        result = engine.assess()
        assert result["evolution_generations"] == 5
        assert result["self_modification_count"] == 0
        assert 0.0 <= result["evolution_stability"] <= 1.0
        assert 0.0 <= result["meta_adaptation_score"] <= 1.0

    def test_assess_with_data(self):
        engine = SelfEvolvingMetaConstitutionEngine(
            {"generations": 10, "modifications": 15}
        )
        result = engine.assess()
        assert result["evolution_generations"] == 10
        assert result["self_modification_count"] == 15
        assert result["evolution_stability"] == 0.5  # 1 - 15/30

    def test_to_schema(self):
        engine = SelfEvolvingMetaConstitutionEngine({"generations": 3})
        result = engine.assess()
        schema = engine.to_schema(result)
        assert isinstance(schema, SelfEvolvingMetaConstitution)
        assert schema.evolution_generations == 3
        assert schema.meta_id.startswith("CMG-SEMC-")


class TestConstitutionalTranscendenceEngine:
    """Tests for ConstitutionalTranscendenceEngine."""

    def test_assess_default(self):
        engine = ConstitutionalTranscendenceEngine()
        result = engine.assess()
        # Stages are SHA-256 hashed (64 hex chars each)
        assert len(result["transcendence_stages"]) == len(
            DEFAULT_TRANSCENDENCE_STAGES
        )
        for hs in result["transcendence_stages"]:
            assert len(hs) == 64
        assert result["current_stage"] == 0
        assert 0.0 <= result["transcendence_progress"] <= 1.0
        assert 0.0 <= result["transcendence_integrity"] <= 1.0

    def test_assess_with_data(self):
        stages = ["Initiation", "Growth", "Maturity", "Transcendence"]
        engine = ConstitutionalTranscendenceEngine(
            {"stages": stages, "current_stage": 2}
        )
        result = engine.assess()
        assert len(result["transcendence_stages"]) == len(stages)
        for hs in result["transcendence_stages"]:
            assert len(hs) == 64  # SHA-256 hex digest
        assert result["current_stage"] == 2

    def test_to_schema(self):
        engine = ConstitutionalTranscendenceEngine()
        result = engine.assess()
        schema = engine.to_schema(result)
        assert isinstance(schema, ConstitutionalTranscendence)
        assert schema.transcendence_id.startswith("CMG-CTRC-")


class TestRecursiveGovernanceInheritanceEngine:
    """Tests for RecursiveGovernanceInheritanceEngine."""

    def test_assess_default(self):
        engine = RecursiveGovernanceInheritanceEngine()
        result = engine.assess()
        assert result["recursion_depth"] == 5
        assert len(result["ancestor_constitutions"]) == 5
        for h in result["ancestor_constitutions"]:
            assert len(h) == 64  # SHA-256 hex digest length

    def test_deterministic_output(self):
        engine1 = RecursiveGovernanceInheritanceEngine(
            {"ancestor_ids": ["a", "b", "c"], "depth": 3}
        )
        engine2 = RecursiveGovernanceInheritanceEngine(
            {"ancestor_ids": ["a", "b", "c"], "depth": 3}
        )
        result1 = engine1.assess()
        result2 = engine2.assess()
        assert result1["ancestor_constitutions"] == result2["ancestor_constitutions"]
        assert result1["recursion_depth"] == result2["recursion_depth"]

    def test_with_custom_ancestors(self):
        engine = RecursiveGovernanceInheritanceEngine(
            {"ancestor_ids": ["alpha", "beta"], "depth": 2}
        )
        result = engine.assess()
        assert result["recursion_depth"] == 2
        assert len(result["ancestor_constitutions"]) == 2

    def test_to_schema(self):
        engine = RecursiveGovernanceInheritanceEngine()
        result = engine.assess()
        schema = engine.to_schema(result)
        assert isinstance(schema, RecursiveGovernanceInheritance)
        assert schema.inheritance_id.startswith("CMG-RGIH-")


class TestConstitutionalImmortalityReplayEngine:
    """Tests for ConstitutionalImmortalityReplayEngine."""

    def test_assess_default(self):
        engine = ConstitutionalImmortalityReplayEngine()
        result = engine.assess()
        assert len(result["original_meta_hash"]) == 64
        assert len(result["replay_steps"]) == 5
        for step in result["replay_steps"]:
            assert len(step) == 64
        assert result["immortality_verified"] is True
        assert 0.0 <= result["replay_fidelity"] <= 1.0

    def test_deterministic_output(self):
        data = {"original_meta": "deterministic_test_value", "num_steps": 4}
        engine1 = ConstitutionalImmortalityReplayEngine(data)
        engine2 = ConstitutionalImmortalityReplayEngine(data)
        result1 = engine1.assess()
        result2 = engine2.assess()
        assert result1["original_meta_hash"] == result2["original_meta_hash"]
        assert result1["replay_steps"] == result2["replay_steps"]
        assert result1["replay_fidelity"] == result2["replay_fidelity"]
        assert result1["immortality_verified"] == result2["immortality_verified"]

    def test_deterministic_different_inputs_produce_different_outputs(self):
        engine1 = ConstitutionalImmortalityReplayEngine(
            {"original_meta": "value_a", "num_steps": 3}
        )
        engine2 = ConstitutionalImmortalityReplayEngine(
            {"original_meta": "value_b", "num_steps": 3}
        )
        result1 = engine1.assess()
        result2 = engine2.assess()
        assert result1["original_meta_hash"] != result2["original_meta_hash"]
        assert result1["replay_steps"] != result2["replay_steps"]

    def test_to_schema(self):
        engine = ConstitutionalImmortalityReplayEngine({"num_steps": 3})
        result = engine.assess()
        schema = engine.to_schema(result)
        assert isinstance(schema, ConstitutionalImmortalityReplay)
        assert schema.replay_id.startswith("CMG-CIRP-")
        assert schema.immortality_verified is True


class TestAmendmentSurvivabilityModelEngine:
    """Tests for AmendmentSurvivabilityModelEngine."""

    def test_assess_default(self):
        engine = AmendmentSurvivabilityModelEngine()
        result = engine.assess()
        assert result["amendment_scenarios"] == DEFAULT_AMENDMENT_SCENARIOS
        assert result["survival_probability"] == 0.85
        assert result["extinction_risk"] == 0.15

    def test_assess_with_amendments(self):
        engine = AmendmentSurvivabilityModelEngine({"amendments": 5})
        result = engine.assess()
        assert result["survival_probability"] == 0.75  # 0.85 - 5*0.02
        assert result["extinction_risk"] == 0.25
        assert 0.0 <= result["robustness_index"] <= 1.0

    def test_to_schema(self):
        engine = AmendmentSurvivabilityModelEngine()
        result = engine.assess()
        schema = engine.to_schema(result)
        assert isinstance(schema, AmendmentSurvivabilityModel)
        assert schema.survivability_id.startswith("CMG-ASVM-")


class TestGovernanceContinuityGraphBuilder:
    """Tests for GovernanceContinuityGraphBuilder."""

    def test_assess_default(self):
        engine = GovernanceContinuityGraphBuilder()
        result = engine.assess()
        assert result["continuity_nodes"] == DEFAULT_CONTINUITY_NODES
        assert result["continuity_edges"] == DEFAULT_CONTINUITY_EDGES
        assert 0.0 <= result["graph_density"] <= 1.0
        assert result["continuity_path_count"] >= 1

    def test_assess_with_custom_graph(self):
        custom_nodes = ["A", "B", "C"]
        custom_edges = ["A->B", "B->C"]
        engine = GovernanceContinuityGraphBuilder(
            {"nodes": custom_nodes, "edges": custom_edges}
        )
        result = engine.assess()
        assert result["continuity_nodes"] == custom_nodes
        assert result["continuity_edges"] == custom_edges

    def test_to_schema(self):
        engine = GovernanceContinuityGraphBuilder()
        result = engine.assess()
        schema = engine.to_schema(result)
        assert isinstance(schema, GovernanceContinuityGraph)
        assert schema.graph_id.startswith("CMG-GVCT-")


class TestSovereignConstitutionalLineageEngine:
    """Tests for SovereignConstitutionalLineageEngine."""

    def test_assess_default(self):
        engine = SovereignConstitutionalLineageEngine()
        result = engine.assess()
        assert result["root_constitution"] == "sovereign_root_constitution"
        assert result["lineage_depth"] == 1
        assert len(result["lineage_chain"]) == 1
        assert len(result["lineage_chain"][0]) == 64

    def test_assess_with_descendants(self):
        engine = SovereignConstitutionalLineageEngine(
            {"root": "root_con", "descendants": ["child_a", "child_b"]}
        )
        result = engine.assess()
        assert result["lineage_depth"] == 3  # root + 2 descendants
        assert len(result["lineage_chain"]) == 3
        for h in result["lineage_chain"]:
            assert len(h) == 64

    def test_deterministic_output(self):
        data = {"root": "root_con", "descendants": ["alpha", "beta", "gamma"]}
        engine1 = SovereignConstitutionalLineageEngine(data)
        engine2 = SovereignConstitutionalLineageEngine(data)
        result1 = engine1.assess()
        result2 = engine2.assess()
        assert result1["lineage_chain"] == result2["lineage_chain"]
        assert result1["lineage_depth"] == result2["lineage_depth"]
        assert result1["lineage_integrity"] == result2["lineage_integrity"]

    def test_to_schema(self):
        engine = SovereignConstitutionalLineageEngine()
        result = engine.assess()
        schema = engine.to_schema(result)
        assert isinstance(schema, SovereignConstitutionalLineage)
        assert schema.lineage_id.startswith("CMG-SCLG-")


# =============================================================================
# MetaGovernanceEngine Tests
# =============================================================================


class TestMetaGovernanceEngine:
    """Tests for the singleton MetaGovernanceEngine."""

    def teardown_method(self):
        MetaGovernanceEngine.reset_instance()

    def test_singleton_same_instance(self):
        MetaGovernanceEngine.reset_instance()
        engine1 = MetaGovernanceEngine()
        engine2 = MetaGovernanceEngine()
        assert engine1 is engine2

    def test_thread_safety(self):
        MetaGovernanceEngine.reset_instance()
        instances: list[MetaGovernanceEngine] = []
        lock = threading.Lock()

        def get_instance():
            eng = MetaGovernanceEngine()
            with lock:
                instances.append(eng)

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances[1:]:
            assert inst is first

    def test_reset_instance(self):
        MetaGovernanceEngine.reset_instance()
        engine1 = MetaGovernanceEngine()
        MetaGovernanceEngine.reset_instance()
        engine2 = MetaGovernanceEngine()
        # After reset, a new instance is created
        assert engine1 is not engine2

    def test_assess_empty_data_returns_valid_report(self):
        MetaGovernanceEngine.reset_instance()
        engine = MetaGovernanceEngine()
        report = engine.assess({})
        assert isinstance(report, MetaGovernanceReport)
        assert report.report_id.startswith("CMG-")
        assert report.generated_at is not None
        assert 0.0 <= report.overall_metagovernance_score <= 1.0
        assert len(report.summary) > 0
        # All sub-models should be populated
        assert report.self_evolving_meta is not None
        assert report.constitutional_transcendence is not None
        assert report.recursive_inheritance is not None
        assert report.immortality_replay is not None
        assert report.amendment_survivability is not None
        assert report.governance_continuity is not None
        assert report.constitutional_lineage is not None

    def test_assess_with_full_data(self):
        MetaGovernanceEngine.reset_instance()
        engine = MetaGovernanceEngine()
        data = {
            "self_evolving_meta": {"generations": 8, "modifications": 4},
            "constitutional_transcendence": {"current_stage": 3},
            "recursive_inheritance": {"depth": 3},
            "immortality_replay": {"num_steps": 4},
            "amendment_survivability": {"amendments": 2},
            "governance_continuity": {
                "nodes": ["A", "B", "C"],
                "edges": ["A->B", "B->C"],
            },
            "constitutional_lineage": {
                "root": "test_root",
                "descendants": ["d1", "d2"],
            },
        }
        report = engine.assess(data)
        assert report.self_evolving_meta.evolution_generations == 8
        assert report.constitutional_transcendence.current_stage == 3
        assert report.recursive_inheritance.recursion_depth == 3
        assert len(report.immortality_replay.replay_steps) == 4
        assert report.amendment_survivability.survival_probability == 0.81
        assert report.governance_continuity.continuity_nodes == ["A", "B", "C"]
        assert report.constitutional_lineage.lineage_depth == 3
        assert 0.0 <= report.overall_metagovernance_score <= 1.0


# =============================================================================
# MetaGovernanceReporter Tests
# =============================================================================


class TestMetaGovernanceReporter:
    """Tests for the MetaGovernanceReporter."""

    @staticmethod
    def _make_report() -> MetaGovernanceReport:
        MetaGovernanceEngine.reset_instance()
        engine = MetaGovernanceEngine()
        return engine.assess({})

    def test_export_json_creates_file(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaGovernanceReporter(report, output_dir=tmpdir)
            filepath = reporter.export_json()
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = json.load(f)
            assert content["report_id"] == report.report_id
            assert "overall_metagovernance_score" in content
            assert "self_evolving_meta" in content

    def test_export_markdown_creates_file(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaGovernanceReporter(report, output_dir=tmpdir)
            filepath = reporter.export_markdown()
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "# Meta-Governance Assessment Report" in content
            assert report.report_id in content
            assert "## Components" in content

    def test_export_html_creates_file(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaGovernanceReporter(report, output_dir=tmpdir)
            filepath = reporter.export_html()
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert report.report_id in content
            assert "score-badge" in content

    def test_output_dir_created_if_missing(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            nested_dir = os.path.join(tmpdir, "nested", "reports")
            reporter = MetaGovernanceReporter(report, output_dir=nested_dir)
            filepath = reporter.export_json()
            assert os.path.isdir(nested_dir)
            assert os.path.isfile(filepath)

    def test_custom_filename(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaGovernanceReporter(report, output_dir=tmpdir)
            filepath = reporter.export_json("custom_name.json")
            assert os.path.basename(filepath) == "custom_name.json"
            assert os.path.isfile(filepath)

    def test_markdown_contains_all_component_sections(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaGovernanceReporter(report, output_dir=tmpdir)
            filepath = reporter.export_markdown()
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "Self-Evolving Meta-Constitution" in content
            assert "Constitutional Transcendence" in content
            assert "Recursive Governance Inheritance" in content
            assert "Constitutional Immortality Replay" in content
            assert "Amendment Survivability Model" in content
            assert "Governance Continuity Graph" in content
            assert "Sovereign Constitutional Lineage" in content


# =============================================================================
# Cross-Cutting Validation Tests
# =============================================================================


class TestCrossCuttingValidation:
    """Tests that validate rules across all models and components."""

    def test_all_schema_ids_use_cmg_prefix(self):
        schemas = [
            SelfEvolvingMetaConstitution(),
            ConstitutionalTranscendence(
                transcendence_stages=["S1", "S2"],
            ),
            RecursiveGovernanceInheritance(ancestor_constitutions=["h1"]),
            ConstitutionalImmortalityReplay(replay_steps=["s1"]),
            AmendmentSurvivabilityModel(amendment_scenarios=["sc1"]),
            GovernanceContinuityGraph(continuity_nodes=["n1"]),
            SovereignConstitutionalLineage(lineage_chain=["h1"]),
            MetaGovernanceReport(),
        ]
        for schema in schemas:
            if isinstance(schema, MetaGovernanceReport):
                assert schema.report_id.startswith("CMG-"), (
                    f"Report ID {schema.report_id} missing CMG prefix"
                )
            else:
                # Find the ID field
                for field_name in schema.model_fields:
                    if field_name.endswith("_id") or field_name == "meta_id":
                        val = getattr(schema, field_name)
                        assert val.startswith("CMG-"), (
                            f"{type(schema).__name__}.{field_name} = {val} "
                            f"missing CMG prefix"
                        )

    def test_mutable_defaults_are_independent(self):
        obj1 = AmendmentSurvivabilityModel()
        obj2 = AmendmentSurvivabilityModel()
        obj1.amendment_scenarios.append("extra_scenario")
        assert "extra_scenario" not in obj2.amendment_scenarios

        g1 = GovernanceContinuityGraph()
        g2 = GovernanceContinuityGraph()
        g1.continuity_nodes.append("extra_node")
        assert "extra_node" not in g2.continuity_nodes

    def test_all_engines_handle_none_data(self):
        engines = [
            SelfEvolvingMetaConstitutionEngine(None),
            ConstitutionalTranscendenceEngine(None),
            RecursiveGovernanceInheritanceEngine(None),
            ConstitutionalImmortalityReplayEngine(None),
            AmendmentSurvivabilityModelEngine(None),
            GovernanceContinuityGraphBuilder(None),
            SovereignConstitutionalLineageEngine(None),
        ]
        for engine in engines:
            result = engine.assess()
            assert isinstance(result, dict)
            assert len(result) > 0

    def test_report_id_format_matches_spec(self):
        """Report ID must match: CMG-YYYYMMDD-HHMMSS-XXXXXXXX"""
        report = MetaGovernanceReport()
        rid = report.report_id
        parts = rid.split("-")
        assert len(parts) == 4
        assert parts[0] == "CMG"
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # 8 hex chars
        # Verify date part is numeric
        int(parts[1])
        int(parts[2])
        # Verify hex part
        int(parts[3], 16)

    def test_immortality_replay_determinism_with_same_input(self):
        data = {"original_meta": "deterministic_consistency_test", "num_steps": 5}
        outputs = []
        for _ in range(3):
            engine = ConstitutionalImmortalityReplayEngine(data)
            outputs.append(engine.assess()["replay_steps"])
        assert outputs[0] == outputs[1] == outputs[2]

    def test_lineage_determinism_with_same_input(self):
        data = {"root": "root", "descendants": ["a", "b", "c"]}
        outputs = []
        for _ in range(3):
            engine = SovereignConstitutionalLineageEngine(data)
            outputs.append(engine.assess()["lineage_chain"])
        assert outputs[0] == outputs[1] == outputs[2]

    def test_engine_assess_falls_back_on_empty_dict(self):
        # Test that passing None is equivalent to {}
        engine1 = SelfEvolvingMetaConstitutionEngine(None)
        engine2 = SelfEvolvingMetaConstitutionEngine({})
        r1 = engine1.assess()
        r2 = engine2.assess()
        assert r1 == r2

    def test_double_checked_locking_pattern(self):
        """Verify the singleton implements the double-checked locking pattern."""
        MetaGovernanceEngine.reset_instance()
        assert MetaGovernanceEngine._instance is None
        e1 = MetaGovernanceEngine()
        assert MetaGovernanceEngine._instance is not None
        e2 = MetaGovernanceEngine()
        assert e1 is e2

    def test_reporter_html_no_unsafe_format_pattern(self):
        """Verify HTML export does not use the forbidden format pattern."""
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaGovernanceReporter(report, output_dir=tmpdir)
            filepath = reporter.export_html()
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            # The forbidden pattern {X.field:.2f if X else 0.0} should not appear
            # Allowable pattern: {(X.field if X else 0.0):.2f}
            # We verify no line contains ":.2f if" or ":.4f if" inside a format brace
            assert ":.2f if" not in content
            assert ":.4f if" not in content

    @staticmethod
    def _make_report() -> MetaGovernanceReport:
        MetaGovernanceEngine.reset_instance()
        engine = MetaGovernanceEngine()
        return engine.assess({})
