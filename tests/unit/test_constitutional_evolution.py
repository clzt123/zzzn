"""Tests for constitutional.evolution — Phase 9: Autonomous Interstellar Sovereign Intelligence Continuum."""
from __future__ import annotations

import json
from datetime import datetime
from uuid import uuid4

import pytest

from constitutional.evolution.schemas import (
    AdaptiveMutationControl,
    AutonomousConstitutionalEvolution,
    ConstitutionalEvolutionReport,
    ConstitutionalInheritanceGraph,
    ConstitutionalMutationSimulation,
    ConstitutionalSurvivalScore,
    ContinuityPreservingAmendment,
    SovereignConstitutionalReplay,
)
from constitutional.evolution.autonomous_evolution import (
    AutonomousConstitutionalEvolutionEngine,
)
from constitutional.evolution.constitutional_replay import (
    SovereignConstitutionalReplayEngine,
)
from constitutional.evolution.continuity_amendments import (
    ContinuityPreservingAmendmentEngine,
)
from constitutional.evolution.engine import (
    ConstitutionalEvolutionEngine,
    get_engine,
)
from constitutional.evolution.inheritance_graph import (
    ConstitutionalInheritanceGraphBuilder,
)
from constitutional.evolution.mutation_controller import (
    AdaptiveMutationController,
)
from constitutional.evolution.mutation_simulator import (
    ConstitutionalMutationSimulator,
)
from constitutional.evolution.reporter import ConstitutionalEvolutionReporter
from constitutional.evolution.survival_scorer import (
    ConstitutionalSurvivalScorer,
)


# ============================================================================
# 1. Schema defaults (8 tests)
# ============================================================================


class TestAutonomousConstitutionalEvolutionDefaults:
    """Tests for AutonomousConstitutionalEvolution default values."""

    def test_default_evolution_id(self) -> None:
        obj = AutonomousConstitutionalEvolution()
        assert obj.evolution_id.startswith("CEV-EVO-")
        assert len(obj.evolution_id) > 0

    def test_default_generation_zero(self) -> None:
        obj = AutonomousConstitutionalEvolution()
        assert obj.evolution_generation == 0

    def test_default_mutation_events_empty(self) -> None:
        obj = AutonomousConstitutionalEvolution()
        assert obj.mutation_events == []

    def test_default_scores_zero(self) -> None:
        obj = AutonomousConstitutionalEvolution()
        assert obj.survival_score == 0.0
        assert obj.evolution_fitness == 0.0


class TestConstitutionalMutationSimulationDefaults:
    """Tests for ConstitutionalMutationSimulation default values."""

    def test_default_mutation_id(self) -> None:
        obj = ConstitutionalMutationSimulation()
        assert obj.mutation_id.startswith("CEV-MUT-")

    def test_default_mutation_type(self) -> None:
        obj = ConstitutionalMutationSimulation()
        assert obj.mutation_type == "point"


class TestContinuityPreservingAmendmentDefaults:
    """Tests for ContinuityPreservingAmendment defaults."""

    def test_default_continuity_preserved(self) -> None:
        obj = ContinuityPreservingAmendment()
        assert obj.continuity_preserved is True


class TestConstitutionalSurvivalScoreDefaults:
    """Tests for ConstitutionalSurvivalScore defaults."""

    def test_default_survival_id(self) -> None:
        obj = ConstitutionalSurvivalScore()
        assert obj.survival_id.startswith("CEV-SRV-")

    def test_default_scores_zero(self) -> None:
        obj = ConstitutionalSurvivalScore()
        assert obj.adaptive_capacity == 0.0
        assert obj.environmental_fit == 0.0
        assert obj.mutation_resilience == 0.0
        assert obj.overall_survival_score == 0.0


class TestAdaptiveMutationControlDefaults:
    """Tests for AdaptiveMutationControl defaults."""

    def test_default_control_id(self) -> None:
        obj = AdaptiveMutationControl()
        assert obj.control_id.startswith("CEV-CTL-")

    def test_default_mutation_rate(self) -> None:
        obj = AdaptiveMutationControl()
        assert obj.mutation_rate == 0.01

    def test_default_controlled_mutations_empty(self) -> None:
        obj = AdaptiveMutationControl()
        assert obj.controlled_mutations == []


class TestConstitutionalInheritanceGraphDefaults:
    """Tests for ConstitutionalInheritanceGraph defaults."""

    def test_default_inheritance_id(self) -> None:
        obj = ConstitutionalInheritanceGraph()
        assert obj.inheritance_id.startswith("CEV-INH-")

    def test_default_inheritance_integrity(self) -> None:
        obj = ConstitutionalInheritanceGraph()
        assert obj.inheritance_integrity == 1.0


class TestSovereignConstitutionalReplayDefaults:
    """Tests for SovereignConstitutionalReplay defaults."""

    def test_default_replay_id(self) -> None:
        obj = SovereignConstitutionalReplay()
        assert obj.replay_id.startswith("CEV-REP-")

    def test_default_replay_fidelity(self) -> None:
        obj = SovereignConstitutionalReplay()
        assert obj.replay_fidelity == 1.0

    def test_default_replay_timestamp(self) -> None:
        obj = SovereignConstitutionalReplay()
        assert isinstance(obj.replay_timestamp, datetime)


class TestConstitutionalEvolutionReportDefaults:
    """Tests for ConstitutionalEvolutionReport defaults."""

    def test_default_report_id(self) -> None:
        obj = ConstitutionalEvolutionReport()
        assert obj.report_id.startswith("CEV-RPT-")

    def test_generated_at_is_datetime(self) -> None:
        obj = ConstitutionalEvolutionReport()
        assert isinstance(obj.generated_at, datetime)

    def test_lists_default_to_empty(self) -> None:
        obj = ConstitutionalEvolutionReport()
        assert obj.mutations == []
        assert obj.amendments == []
        assert obj.replays == []


# ============================================================================
# 2. Component class tests (7 components x ~2-3 tests each)
# ============================================================================


class TestAutonomousConstitutionalEvolutionEngine:
    """Tests for the evolution engine component."""

    def test_evolve_generates_event_list(self) -> None:
        engine = AutonomousConstitutionalEvolutionEngine()
        result = engine.evolve({
            "articles": ["art1", "art2"],
            "amendments": ["amdA", "amdB"],
            "generation": 3,
        })
        assert result["evolution_generation"] == 4
        assert len(result["mutation_events"]) == 2
        assert result["survival_score"] > 0.0
        assert result["evolution_fitness"] > 0.0

    def test_evolve_empty_articles(self) -> None:
        engine = AutonomousConstitutionalEvolutionEngine()
        result = engine.evolve({
            "articles": [],
            "amendments": [],
        })
        assert result["evolution_generation"] == 1
        assert result["survival_score"] == 0.0

    def test_to_schema_returns_correct_type(self) -> None:
        engine = AutonomousConstitutionalEvolutionEngine()
        result = engine.evolve({"articles": ["a"], "amendments": []})
        schema = engine.to_schema(result)
        assert isinstance(schema, AutonomousConstitutionalEvolution)
        assert schema.evolution_generation == 1


class TestConstitutionalMutationSimulator:
    """Tests for the mutation simulator component."""

    def test_simulate_produces_rollback_hash(self) -> None:
        simulator = ConstitutionalMutationSimulator()
        result = simulator.simulate({
            "target": "primum non nocere",
            "mutation_type": "point",
            "seed": 42,
        })
        assert len(result["rollback_hash"]) == 64
        assert result["mutation_type"] == "point"
        assert result["mutation_impact_score"] >= 0.0

    def test_simulate_invalid_mutation_type_defaults_to_point(self) -> None:
        simulator = ConstitutionalMutationSimulator()
        result = simulator.simulate({
            "target": "test text",
            "mutation_type": "invalid_type",
            "seed": 1,
        })
        assert result["mutation_type"] == "point"

    def test_simulate_empty_target(self) -> None:
        simulator = ConstitutionalMutationSimulator()
        result = simulator.simulate({"target": "", "seed": 7})
        assert result["mutation_impact_score"] == 0.0

    def test_to_schema_returns_correct_type(self) -> None:
        simulator = ConstitutionalMutationSimulator()
        result = simulator.simulate({"target": "abc", "seed": 99})
        schema = simulator.to_schema(result)
        assert isinstance(schema, ConstitutionalMutationSimulation)


class TestContinuityPreservingAmendmentEngine:
    """Tests for the amendment engine component."""

    def test_create_produces_signature(self) -> None:
        engine = ContinuityPreservingAmendmentEngine()
        result = engine.create({"text": "Amendment I", "generation": 1, "prior_hash": "abc123"})
        assert len(result["amendment_signature"]) == 64
        assert result["continuity_preserved"] is True

    def test_verify_returns_true_for_valid_signature(self) -> None:
        engine = ContinuityPreservingAmendmentEngine()
        result = engine.create({"text": "Amendment II", "generation": 2})
        assert engine.verify(result) is True

    def test_batch_create_chains_amendments(self) -> None:
        engine = ContinuityPreservingAmendmentEngine()
        batch = [
            {"text": "First amendment"},
            {"text": "Second amendment"},
        ]
        results = engine.batch_create(batch)
        assert len(results) == 2
        # Second amendment's prior hash should equal first amendment's signature
        assert results[1]["_prior_hash"] == results[0]["amendment_signature"]

    def test_to_schema_returns_correct_type(self) -> None:
        engine = ContinuityPreservingAmendmentEngine()
        result = engine.create({"text": "Amd X", "generation": 0})
        schema = engine.to_schema(result)
        assert isinstance(schema, ContinuityPreservingAmendment)


class TestConstitutionalSurvivalScorer:
    """Tests for the survival scorer component."""

    def test_score_computes_all_factors(self) -> None:
        scorer = ConstitutionalSurvivalScorer()
        result = scorer.score({
            "articles": ["a1", "a2", "a3"],
            "amendments": ["amd1"],
            "mutation_events": ["mut1", "mut2"],
            "environmental_signals": ["env1", "env1", "env2"],
        })
        assert result["adaptive_capacity"] > 0.0
        assert result["environmental_fit"] > 0.0
        assert result["mutation_resilience"] > 0.0
        assert result["overall_survival_score"] > 0.0

    def test_score_empty_inputs(self) -> None:
        scorer = ConstitutionalSurvivalScorer()
        result = scorer.score({
            "articles": [],
            "amendments": [],
            "mutation_events": [],
            "environmental_signals": [],
        })
        assert result["adaptive_capacity"] == 0.5
        assert result["environmental_fit"] == 0.5
        assert result["mutation_resilience"] == 0.5

    def test_to_schema_returns_correct_type(self) -> None:
        scorer = ConstitutionalSurvivalScorer()
        result = scorer.score({"articles": ["a"], "amendments": [], "mutation_events": [], "environmental_signals": []})
        schema = scorer.to_schema(result)
        assert isinstance(schema, ConstitutionalSurvivalScore)


class TestAdaptiveMutationController:
    """Tests for the mutation controller component."""

    def test_control_adjusts_rate_based_on_stability(self) -> None:
        controller = AdaptiveMutationController()
        result = controller.control({
            "mutation_history": ["m1", "m2"],
            "stability_signals": [0.8, 0.9],
            "base_rate": 0.01,
            "target_stability": 0.5,
        })
        # High stability => rate should decrease
        assert result["mutation_rate"] < 0.01
        assert result["mutation_stability"] > 0.7
        assert result["control_effectiveness"] > 0.0

    def test_control_increases_rate_when_unstable(self) -> None:
        controller = AdaptiveMutationController()
        result = controller.control({
            "mutation_history": [],
            "stability_signals": [0.1, 0.2],
            "base_rate": 0.01,
            "target_stability": 0.5,
        })
        # Low stability => rate should increase
        assert result["mutation_rate"] > 0.01

    def test_to_schema_returns_correct_type(self) -> None:
        controller = AdaptiveMutationController()
        result = controller.control({
            "mutation_history": [],
            "stability_signals": [],
            "base_rate": 0.01,
        })
        schema = controller.to_schema(result)
        assert isinstance(schema, AdaptiveMutationControl)


class TestConstitutionalInheritanceGraphBuilder:
    """Tests for the inheritance graph component."""

    def test_build_computes_depth_and_integrity(self) -> None:
        builder = ConstitutionalInheritanceGraphBuilder()
        result = builder.build({
            "parent": "constitution-v1-hash",
            "children": ["child1", "child2"],
            "depth": 2,
        })
        assert result["inheritance_depth"] == 3
        assert result["inheritance_integrity"] < 1.0  # decays with depth
        assert result["parent_constitution"] == "constitution-v1-hash"

    def test_analyze_lineage_produces_chain(self) -> None:
        builder = ConstitutionalInheritanceGraphBuilder()
        generations = [
            {"parent": "root", "children": ["gen1"]},
            {"parent": "gen1", "children": ["gen2"]},
            {"parent": "gen2", "children": ["gen3"]},
        ]
        analysis = builder.analyze_lineage(generations)
        assert analysis["chain_depth"] == 3
        assert "chain_hash" in analysis
        assert len(analysis["nodes"]) == 3

    def test_to_schema_returns_correct_type(self) -> None:
        builder = ConstitutionalInheritanceGraphBuilder()
        result = builder.build({"parent": "p", "children": ["c"]})
        schema = builder.to_schema(result)
        assert isinstance(schema, ConstitutionalInheritanceGraph)


class TestSovereignConstitutionalReplayEngine:
    """Tests for the replay engine component."""

    def test_record_produces_replay_sequence(self) -> None:
        engine = SovereignConstitutionalReplayEngine()
        result = engine.record({
            "steps": ["step1: enact", "step2: amend", "step3: ratify"],
        })
        assert len(result["replay_sequence"]) == 3
        assert len(result["original_constitution_hash"]) == 64
        assert result["replay_fidelity"] == 1.0

    def test_record_empty_steps(self) -> None:
        engine = SovereignConstitutionalReplayEngine()
        result = engine.record({"steps": []})
        assert result["replay_sequence"] == []
        assert result["replay_fidelity"] == 1.0

    def test_batch_replay_processes_multiple(self) -> None:
        engine = SovereignConstitutionalReplayEngine()
        replays = [
            {"steps": ["a", "b"]},
            {"steps": ["c"]},
        ]
        results = engine.batch_replay(replays)
        assert len(results) == 2
        assert len(results[0]["replay_sequence"]) == 2
        assert len(results[1]["replay_sequence"]) == 1

    def test_to_schema_returns_correct_type(self) -> None:
        engine = SovereignConstitutionalReplayEngine()
        result = engine.record({"steps": ["s1"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, SovereignConstitutionalReplay)


# ============================================================================
# 3. Engine singleton tests
# ============================================================================


class TestConstitutionalEvolutionEngine:
    """Tests for the singleton orchestrator engine."""

    def test_singleton_returns_same_instance(self) -> None:
        ConstitutionalEvolutionEngine.reset_instance()
        e1 = ConstitutionalEvolutionEngine()
        e2 = ConstitutionalEvolutionEngine()
        assert e1 is e2

    def test_get_engine_returns_instance(self) -> None:
        ConstitutionalEvolutionEngine.reset_instance()
        engine = get_engine()
        assert isinstance(engine, ConstitutionalEvolutionEngine)

    def test_assess_empty_data_returns_report(self) -> None:
        ConstitutionalEvolutionEngine.reset_instance()
        engine = ConstitutionalEvolutionEngine()
        report = engine.assess({})
        assert isinstance(report, ConstitutionalEvolutionReport)
        assert report.report_id.startswith("CEV-")
        assert report.overall_evolution_score >= 0.0

    def test_assess_full_data_returns_complete_report(self) -> None:
        ConstitutionalEvolutionEngine.reset_instance()
        engine = ConstitutionalEvolutionEngine()
        data = {
            "evolution": {
                "articles": ["article I", "article II"],
                "amendments": ["amendment A"],
                "generation": 2,
            },
            "mutation": {
                "target": "constitutional text",
                "mutation_type": "substitution",
                "seed": 42,
            },
            "amendment": {
                "text": "Preserve fundamental principles",
                "generation": 3,
            },
            "survival": {
                "articles": ["a1"],
                "amendments": ["am1"],
                "mutation_events": ["ev1"],
                "environmental_signals": ["sig1", "sig2"],
            },
            "control": {
                "mutation_history": ["m1"],
                "stability_signals": [0.6],
            },
            "inheritance": {
                "parent": "root-constitution",
                "children": ["branch1"],
            },
            "replay": {
                "steps": ["initialize", "evolve", "ratify"],
            },
        }
        report = engine.assess(data)
        assert report.evolution is not None
        assert len(report.mutations) > 0
        assert len(report.amendments) > 0
        assert report.survival_score is not None
        assert report.mutation_control is not None
        assert report.inheritance_graph is not None
        assert len(report.replays) > 0
        assert report.overall_evolution_score > 0.0
        assert len(report.summary) > 0

    def test_report_id_format(self) -> None:
        ConstitutionalEvolutionEngine.reset_instance()
        engine = ConstitutionalEvolutionEngine()
        report = engine.assess({})
        # Format: CEV-YYYYMMDD-HHMMSS-xxxxxxxx
        parts = report.report_id.split("-")
        assert parts[0] == "CEV"
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # 8 hex chars

    def test_reset_instance_creates_new_engine(self) -> None:
        ConstitutionalEvolutionEngine.reset_instance()
        e1 = ConstitutionalEvolutionEngine()
        ConstitutionalEvolutionEngine.reset_instance()
        e2 = ConstitutionalEvolutionEngine()
        assert e1 is not e2


# ============================================================================
# 4. Reporter tests
# ============================================================================


class TestConstitutionalEvolutionReporter:
    """Tests for the reporter component."""

    @pytest.fixture
    def sample_report(self) -> ConstitutionalEvolutionReport:
        ConstitutionalEvolutionEngine.reset_instance()
        engine = ConstitutionalEvolutionEngine()
        return engine.assess({
            "evolution": {
                "articles": ["article 1", "article 2"],
                "amendments": ["amend 1"],
                "generation": 5,
            },
            "mutation": {"target": "text", "mutation_type": "point", "seed": 1},
            "amendment": {"text": "preserve liberty", "generation": 1},
            "survival": {
                "articles": ["a1"],
                "amendments": ["am1"],
                "mutation_events": ["me1"],
                "environmental_signals": ["sig1"],
            },
            "control": {
                "mutation_history": ["mh1"],
                "stability_signals": [0.5],
            },
            "inheritance": {"parent": "root", "children": ["child"]},
            "replay": {"steps": ["step1", "step2"]},
        })

    def test_export_json_returns_valid_json(self, sample_report: ConstitutionalEvolutionReport) -> None:
        reporter = ConstitutionalEvolutionReporter()
        json_str = reporter.export_json(sample_report)
        parsed = json.loads(json_str)
        assert parsed["report_id"].startswith("CEV-")
        assert "overall_evolution_score" in parsed

    def test_export_markdown_contains_sections(self, sample_report: ConstitutionalEvolutionReport) -> None:
        reporter = ConstitutionalEvolutionReporter()
        md = reporter.export_markdown(sample_report)
        assert "# Constitutional Evolution Report" in md
        assert "## Evolution" in md
        assert "## Mutations" in md
        assert "## Amendments" in md
        assert "## Survival Score" in md
        assert "## Mutation Control" in md
        assert "## Inheritance Graph" in md
        assert "## Replays" in md

    def test_export_html_contains_tags(self, sample_report: ConstitutionalEvolutionReport) -> None:
        reporter = ConstitutionalEvolutionReporter()
        html = reporter.export_html(sample_report)
        assert "<html>" in html
        assert "<title>Constitutional Evolution Report</title>" in html
        assert "</html>" in html

    def test_export_json_empty_report(self) -> None:
        reporter = ConstitutionalEvolutionReporter()
        report = ConstitutionalEvolutionReport()
        json_str = reporter.export_json(report)
        parsed = json.loads(json_str)
        assert parsed["mutations"] == []
        assert parsed["amendments"] == []
        assert parsed["replays"] == []

    def test_export_markdown_empty_report(self) -> None:
        reporter = ConstitutionalEvolutionReporter()
        report = ConstitutionalEvolutionReport()
        md = reporter.export_markdown(report)
        assert "# Constitutional Evolution Report" in md
