"""tests/unit/test_civilization_simulation.py — comprehensive tests for simulation/civilization/ package"""

from __future__ import annotations

import json
import os

import pytest

from simulation.civilization.schemas import (
    CivilizationReplay,
    CivilizationResilienceScore,
    CivilizationSimulationReport,
    CivilizationTimelineReplay,
    ConstitutionalMutationReplay,
    EcosystemEvolutionSimulation,
    GovernanceFutureSimulation,
    SovereigntyStressTest,
)
from simulation.civilization.civilization_replay import CivilizationReplayEngine
from simulation.civilization.governance_simulator import GovernanceFutureSimulator
from simulation.civilization.ecosystem_simulator import EcosystemEvolutionSimulator
from simulation.civilization.mutation_replay import ConstitutionalMutationReplayer
from simulation.civilization.stress_tester import SovereigntyStressTester
from simulation.civilization.resilience_scorer import CivilizationResilienceScorer
from simulation.civilization.timeline_replay import CivilizationTimelineReplayer
from simulation.civilization.engine import (
    PREFIX,
    CivilizationSimulationEngine,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def assert_valid_sha256(value: str) -> None:
    """Assert that a string is a valid hex-encoded SHA-256 hash (64 hex chars)."""
    assert len(value) == 64, f"Expected 64 hex chars, got {len(value)}: {value}"
    assert all(c in "0123456789abcdef" for c in value), f"Invalid hex in: {value}"


# ---------------------------------------------------------------------------
# Schema tests
# ---------------------------------------------------------------------------

class TestCivilizationReplaySchema:
    def test_default_construction(self):
        obj = CivilizationReplay(replay_id="r1")
        assert obj.replay_id == "r1"
        assert obj.replay_fidelity_pct == 100.0
        assert obj.replay_seed == 0
        assert obj.scenario_name == ""
        assert obj.deterministic_hash == ""
        assert obj.immutable_manifest == ""

    def test_full_construction(self):
        obj = CivilizationReplay(
            replay_id="R001",
            scenario_name="ancient_rome",
            civilization_state_snapshot='{"pop": 1000000}',
            replay_seed=123,
            deterministic_hash="a" * 64,
            immutable_manifest="b" * 64,
            replay_fidelity_pct=95.5,
        )
        assert obj.replay_seed == 123
        assert obj.replay_fidelity_pct == 95.5

    def test_serialization_roundtrip(self):
        obj = CivilizationReplay(replay_id="r1", scenario_name="test", replay_seed=42)
        dumped = obj.model_dump()
        loaded = CivilizationReplay(**dumped)
        assert loaded.replay_id == obj.replay_id
        assert loaded.replay_seed == obj.replay_seed


class TestGovernanceFutureSimulationSchema:
    def test_default_construction(self):
        obj = GovernanceFutureSimulation(simulation_id="s1")
        assert obj.simulation_id == "s1"
        assert obj.simulated_period_days == 0
        assert obj.projected_outcomes == []
        assert obj.simulation_confidence == 100.0

    def test_full_construction(self):
        outcomes = [{"scenario": "test", "score": 0.9}]
        obj = GovernanceFutureSimulation(
            simulation_id="GF001",
            governance_model="participatory",
            simulated_period_days=180,
            projected_outcomes=outcomes,
            simulation_confidence=88.0,
            branching_scenarios=3,
            deterministic_hash="c" * 64,
        )
        assert obj.governance_model == "participatory"
        assert len(obj.projected_outcomes) == 1


class TestEcosystemEvolutionSimulationSchema:
    def test_default_construction(self):
        obj = EcosystemEvolutionSimulation(simulation_id="e1")
        assert obj.evolution_steps == 0
        assert obj.final_equilibrium_score == 0.0
        assert obj.diversity_trajectory == []

    def test_with_data(self):
        obj = EcosystemEvolutionSimulation(
            simulation_id="EE001",
            ecosystem_config={"type": "forest"},
            evolution_steps=500,
            emergent_behaviors=["symbiosis"],
            diversity_trajectory=[0.1, 0.3, 0.7],
            final_equilibrium_score=0.92,
            simulation_hash="d" * 64,
        )
        assert obj.final_equilibrium_score == 0.92
        assert len(obj.diversity_trajectory) == 3


class TestConstitutionalMutationReplaySchema:
    def test_default_construction(self):
        obj = ConstitutionalMutationReplay(replay_id="m1")
        assert obj.replay_id == "m1"
        assert obj.mutation_sequence == []
        assert obj.replay_consistency == 100.0

    def test_with_mutations(self):
        obj = ConstitutionalMutationReplay(
            replay_id="CM001",
            original_constitution_hash="e" * 64,
            mutation_sequence=["amendment_1", "amendment_2"],
            replay_consistency=97.0,
            mutation_impact_score=0.45,
        )
        assert len(obj.mutation_sequence) == 2
        assert obj.mutation_impact_score == 0.45


class TestSovereigntyStressTestSchema:
    def test_default_construction(self):
        obj = SovereigntyStressTest(test_id="t1")
        assert obj.test_id == "t1"
        assert obj.stress_scenarios == []
        assert obj.resilience_under_stress == 100.0
        assert obj.recovery_capability == 0.0

    def test_with_scenarios(self):
        obj = SovereigntyStressTest(
            test_id="ST001",
            stress_scenarios=["invasion", "famine"],
            resilience_under_stress=65.0,
            breaking_points=[{"scenario": "invasion", "triggered": True}],
            recovery_capability=0.55,
            test_hash="f" * 64,
        )
        assert len(obj.stress_scenarios) == 2
        assert len(obj.breaking_points) == 1
        assert obj.resilience_under_stress == 65.0


class TestCivilizationResilienceScoreSchema:
    def test_default_construction(self):
        obj = CivilizationResilienceScore(score_id="rs1")
        assert obj.score_id == "rs1"
        assert obj.resilience_dimensions == {}
        assert obj.overall_resilience == 0.0

    def test_with_dimensions(self):
        dims = {"economic": 0.8, "social": 0.7}
        obj = CivilizationResilienceScore(
            score_id="RS001",
            resilience_dimensions=dims,
            overall_resilience=0.75,
            stress_tolerance=0.68,
            adaptation_speed=0.72,
            scoring_model_hash="a" * 64,
        )
        assert obj.overall_resilience == 0.75
        assert obj.stress_tolerance == 0.68


class TestCivilizationTimelineReplaySchema:
    def test_default_construction(self):
        obj = CivilizationTimelineReplay(timeline_id="tl1")
        assert obj.timeline_id == "tl1"
        assert obj.timeline_events == []
        assert obj.branching_points == 0
        assert obj.divergence_index == 0.0

    def test_with_events(self):
        events = [{"epoch": "classical", "event": "enlightenment"}]
        obj = CivilizationTimelineReplay(
            timeline_id="TL001",
            start_epoch="0000-01-01",
            end_epoch="3000-01-01",
            timeline_events=events,
            timeline_integrity_hash="b" * 64,
            branching_points=5,
            divergence_index=0.12,
        )
        assert len(obj.timeline_events) == 1
        assert obj.branching_points == 5


class TestCivilizationSimulationReportSchema:
    def test_default_construction(self):
        obj = CivilizationSimulationReport(report_id="rpt1")
        assert obj.report_id == "rpt1"
        assert obj.replays == []
        assert obj.governance_simulations == []
        assert obj.ecosystem_simulations == []
        assert obj.mutation_replays == []
        assert obj.stress_tests == []
        assert obj.resilience_scores == []
        assert obj.timeline_replays == []
        assert obj.overall_simulation_score == 0.0
        assert obj.summary == ""

    def test_full_report(self):
        replay = CivilizationReplay(replay_id="r1")
        gov = GovernanceFutureSimulation(simulation_id="g1")
        report = CivilizationSimulationReport(
            report_id="rpt_full",
            replays=[replay],
            governance_simulations=[gov],
            overall_simulation_score=87.5,
            summary="All systems nominal.",
        )
        assert len(report.replays) == 1
        assert len(report.governance_simulations) == 1
        assert report.overall_simulation_score == 87.5


# ---------------------------------------------------------------------------
# Component engine tests
# ---------------------------------------------------------------------------

class TestCivilizationReplayEngine:
    def setup_method(self):
        self.engine = CivilizationReplayEngine()

    def test_replay_empty_data(self):
        result = self.engine.replay()
        assert_valid_sha256(result["deterministic_hash"])
        assert_valid_sha256(result["immutable_manifest"])
        assert result["replay_seed"] == 42
        assert result["replay_fidelity_pct"] == 100.0

    def test_replay_with_data(self):
        result = self.engine.replay({"scenario_name": "rome", "state": {"pop": 1e6}, "seed": 42}, seed=7)
        assert_valid_sha256(result["deterministic_hash"])
        assert result["scenario_name"] == "rome"
        assert result["replay_seed"] == 7

    def test_determinism(self):
        result_a = self.engine.replay({"state": {"x": 1}}, seed=42)
        result_b = self.engine.replay({"state": {"x": 1}}, seed=42)
        assert result_a["deterministic_hash"] == result_b["deterministic_hash"]

    def test_to_schema(self):
        result = self.engine.replay({"scenario_name": "test"})
        schema = self.engine.to_schema(result)
        assert isinstance(schema, CivilizationReplay)
        assert schema.replay_id.startswith("SIMC-CR-")
        assert_valid_sha256(schema.deterministic_hash)


class TestGovernanceFutureSimulator:
    def setup_method(self):
        self.sim = GovernanceFutureSimulator()

    def test_simulate_default(self):
        result = self.sim.simulate()
        assert_valid_sha256(result["deterministic_hash"])
        assert result["governance_model"] == "democratic"
        assert result["simulated_period_days"] == 365
        assert len(result["projected_outcomes"]) == 3

    def test_simulate_with_data(self):
        result = self.sim.simulate({"model": "autocratic", "period_days": 90}, seed=99)
        assert result["governance_model"] == "autocratic"
        assert result["simulated_period_days"] == 90
        assert result["branching_scenarios"] == 3

    def test_determinism(self):
        a = self.sim.simulate({"model": "x"}, seed=1)
        b = self.sim.simulate({"model": "x"}, seed=1)
        assert a["deterministic_hash"] == b["deterministic_hash"]

    def test_to_schema(self):
        result = self.sim.simulate()
        schema = self.sim.to_schema(result)
        assert isinstance(schema, GovernanceFutureSimulation)
        assert schema.simulation_id.startswith("SIMC-GF-")
        assert_valid_sha256(schema.deterministic_hash)


class TestEcosystemEvolutionSimulator:
    def setup_method(self):
        self.sim = EcosystemEvolutionSimulator()

    def test_simulate_default(self):
        result = self.sim.simulate()
        assert_valid_sha256(result["simulation_hash"])
        assert result["evolution_steps"] == 100
        assert len(result["emergent_behaviors"]) == 3
        assert len(result["diversity_trajectory"]) == 10

    def test_simulate_with_data(self):
        result = self.sim.simulate({"config": {"type": "ocean"}, "steps": 50, "final_equilibrium": 0.72}, seed=5)
        assert result["evolution_steps"] == 50
        assert result["final_equilibrium_score"] == 0.72

    def test_determinism(self):
        a = self.sim.simulate({"steps": 10}, seed=42)
        b = self.sim.simulate({"steps": 10}, seed=42)
        assert a["simulation_hash"] == b["simulation_hash"]

    def test_to_schema(self):
        result = self.sim.simulate()
        schema = self.sim.to_schema(result)
        assert isinstance(schema, EcosystemEvolutionSimulation)
        assert schema.simulation_id.startswith("SIMC-EE-")
        assert_valid_sha256(schema.simulation_hash)


class TestConstitutionalMutationReplayer:
    def setup_method(self):
        self.replayer = ConstitutionalMutationReplayer()

    def test_replay_default(self):
        result = self.replayer.replay()
        assert_valid_sha256(result["original_constitution_hash"])
        assert len(result["mutation_sequence"]) == 3
        assert result["replay_consistency"] == 100.0

    def test_replay_with_data(self):
        result = self.replayer.replay(
            {"constitution": {"version": "2.0"}, "mutations": ["a1"], "consistency": 88.0, "impact_score": 0.33}, seed=12
        )
        assert len(result["mutation_sequence"]) == 1
        assert result["replay_consistency"] == 88.0
        assert result["mutation_impact_score"] == 0.33

    def test_to_schema(self):
        result = self.replayer.replay()
        schema = self.replayer.to_schema(result)
        assert isinstance(schema, ConstitutionalMutationReplay)
        assert schema.replay_id.startswith("SIMC-CM-")


class TestSovereigntyStressTester:
    def setup_method(self):
        self.tester = SovereigntyStressTester()

    def test_test_default(self):
        result = self.tester.test()
        assert_valid_sha256(result["test_hash"])
        assert len(result["stress_scenarios"]) == 5
        assert result["resilience_under_stress"] == 75.0
        assert result["recovery_capability"] == 0.7

    def test_test_with_data(self):
        result = self.tester.test({"scenarios": ["war"], "resilience": 50.0, "recovery": 0.3}, seed=77)
        assert len(result["stress_scenarios"]) == 1
        assert result["resilience_under_stress"] == 50.0

    def test_to_schema(self):
        result = self.tester.test()
        schema = self.tester.to_schema(result)
        assert isinstance(schema, SovereigntyStressTest)
        assert schema.test_id.startswith("SIMC-ST-")
        assert_valid_sha256(schema.test_hash)


class TestCivilizationResilienceScorer:
    def setup_method(self):
        self.scorer = CivilizationResilienceScorer()

    def test_score_default(self):
        result = self.scorer.score()
        assert_valid_sha256(result["scoring_model_hash"])
        dims = result["resilience_dimensions"]
        assert "economic" in dims
        assert result["stress_tolerance"] == 0.75
        assert result["adaptation_speed"] == 0.68
        # overall should be computed as average of dimensions
        expected_avg = sum(dims.values()) / len(dims)
        assert abs(result["overall_resilience"] - expected_avg) < 0.001

    def test_score_with_explicit_overall(self):
        result = self.scorer.score({"dimensions": {"a": 0.5, "b": 0.9}, "overall": 0.88})
        assert result["overall_resilience"] == 0.88

    def test_to_schema(self):
        result = self.scorer.score()
        schema = self.scorer.to_schema(result)
        assert isinstance(schema, CivilizationResilienceScore)
        assert schema.score_id.startswith("SIMC-RS-")
        assert_valid_sha256(schema.scoring_model_hash)


class TestCivilizationTimelineReplayer:
    def setup_method(self):
        self.replayer = CivilizationTimelineReplayer()

    def test_replay_default(self):
        result = self.replayer.replay()
        assert_valid_sha256(result["timeline_integrity_hash"])
        assert len(result["timeline_events"]) == 5
        assert result["start_epoch"] == "0001-01-01"
        assert result["end_epoch"] == "9999-12-31"

    def test_replay_with_data(self):
        events = [{"epoch": "modern", "event": "digital_revolution"}]
        result = self.replayer.replay({"events": events, "divergence": 0.05}, seed=33)
        assert len(result["timeline_events"]) == 1
        assert result["divergence_index"] == 0.05

    def test_determinism(self):
        a = self.replayer.replay({"events": [{"e": "a"}]}, seed=42)
        b = self.replayer.replay({"events": [{"e": "a"}]}, seed=42)
        assert a["timeline_integrity_hash"] == b["timeline_integrity_hash"]

    def test_to_schema(self):
        result = self.replayer.replay()
        schema = self.replayer.to_schema(result)
        assert isinstance(schema, CivilizationTimelineReplay)
        assert schema.timeline_id.startswith("SIMC-TL-")
        assert_valid_sha256(schema.timeline_integrity_hash)


# ---------------------------------------------------------------------------
# Engine integration tests
# ---------------------------------------------------------------------------

class TestCivilizationSimulationEngine:
    def setup_method(self):
        CivilizationSimulationEngine.reset_instance()
        self.engine = CivilizationSimulationEngine.get_instance()

    def teardown_method(self):
        CivilizationSimulationEngine.reset_instance()

    def test_singleton(self):
        e1 = CivilizationSimulationEngine.get_instance()
        e2 = CivilizationSimulationEngine.get_instance()
        assert e1 is e2

    def test_assess_empty_data(self):
        report = self.engine.assess()
        assert isinstance(report, CivilizationSimulationReport)
        assert report.report_id.startswith(PREFIX + "-")
        assert report.summary == "No civilization simulation data available"
        assert report.overall_simulation_score == 100.0

    def test_assess_full_data(self):
        data = {
            "replay_data": {"scenario_name": "rome", "state": {"pop": 1000}},
            "governance_sim_data": {"model": "democratic"},
            "ecosystem_sim_data": {"config": {"type": "forest"}},
            "mutation_replay_data": {"constitution": {"v": "1.0"}},
            "stress_test_data": {"scenarios": ["war"]},
            "resilience_data": {"dimensions": {"a": 0.5, "b": 0.5}},
            "timeline_data": {"events": [{"e": "x"}]},
        }
        report = self.engine.assess(data)
        assert len(report.replays) == 1
        assert len(report.governance_simulations) == 1
        assert len(report.ecosystem_simulations) == 1
        assert len(report.mutation_replays) == 1
        assert len(report.stress_tests) == 1
        assert len(report.resilience_scores) == 1
        assert len(report.timeline_replays) == 1
        assert report.overall_simulation_score > 0
        assert "7 components" in report.summary or "7 results" in report.summary

    def test_assess_with_seed(self):
        a = self.engine.assess({"seed": 1, "replay_data": {"state": {"x": 1}}})
        b = self.engine.assess({"seed": 1, "replay_data": {"state": {"x": 1}}})
        assert a.replays[0].deterministic_hash == b.replays[0].deterministic_hash

    def test_report_id_format(self):
        report = self.engine.assess({"replay_data": {"state": {}}})
        rid = report.report_id
        # SIMC-YYYYMMDD-HHMMSS-xxxxxxxx
        parts = rid.split("-")
        assert parts[0] == "SIMC"
        assert len(parts) == 4  # SIMC, YYYYMMDD, HHMMSS, hex
        assert len(parts[3]) == 8  # uuid hex


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestCivilizationSimulationReporter:
    def setup_method(self):
        from simulation.civilization.reporter import CivilizationSimulationReporter

        self.reporter = CivilizationSimulationReporter(output_dir="operations/reports/output")
        self.report = CivilizationSimulationReport(
            report_id="SIMC-TEST-001",
            replays=[CivilizationReplay(replay_id="r1", scenario_name="test")],
            governance_simulations=[GovernanceFutureSimulation(simulation_id="g1", governance_model="demo")],
            overall_simulation_score=85.0,
            summary="Test report.",
        )

    def test_export_json(self):
        path = self.reporter.export_json(self.report)
        assert os.path.exists(path)
        content = json.loads(open(path, "r", encoding="utf-8").read())
        assert content["report_id"] == "SIMC-TEST-001"

    def test_export_markdown(self):
        path = self.reporter.export_markdown(self.report)
        assert os.path.exists(path)
        content = open(path, "r", encoding="utf-8").read()
        assert "SIMC-TEST-001" in content
        assert "85.0%" in content

    def test_export_html(self):
        path = self.reporter.export_html(self.report)
        assert os.path.exists(path)
        content = open(path, "r", encoding="utf-8").read()
        assert "<!DOCTYPE html>" in content
        assert "SIMC-TEST-001" in content

    def test_export_grafana_json(self):
        path = self.reporter.export_grafana_json(self.report)
        assert os.path.exists(path)
        content = json.loads(open(path, "r", encoding="utf-8").read())
        assert "dashboard" in content
        assert len(content["dashboard"]["panels"]) == 8


# ---------------------------------------------------------------------------
# Version and prefix checks
# ---------------------------------------------------------------------------

def test_package_version():
    import simulation.civilization

    assert simulation.civilization.__version__ == "1.0.0"


def test_prefix_constant():
    assert PREFIX == "SIMC"
