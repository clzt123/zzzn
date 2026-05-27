"""tests/unit/test_continuum_simulation.py — comprehensive tests for simulation/continuum/ package"""

from __future__ import annotations

import json
import os

import pytest

from simulation.continuum.schemas import (
    PREFIX,
    CivilizationContinuityReplay,
    ConstitutionalFutureReplay,
    ContinuityResilienceScore,
    ContinuumSimulationReport,
    EcosystemSurvivabilitySimulation,
    ExistentialStressTest,
    GovernanceImmortalitySimulation,
    LongHorizonDeterministicReplay,
)
from simulation.continuum.continuity_replay import CivilizationContinuityReplayEngine
from simulation.continuum.constitutional_replay import ConstitutionalFutureReplayEngine
from simulation.continuum.ecosystem_survivability import EcosystemSurvivabilitySimulator
from simulation.continuum.governance_immortality import GovernanceImmortalitySimulator
from simulation.continuum.long_horizon_replay import LongHorizonDeterministicReplayEngine
from simulation.continuum.existential_stress import ExistentialStressTester
from simulation.continuum.resilience_scorer import ContinuityResilienceScorer
from simulation.continuum.engine import ContinuumSimulationEngine
from simulation.continuum.reporter import ContinuumSimulationReporter


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def assert_valid_sha256(value: str) -> None:
    """Assert that a string is a valid hex-encoded SHA-256 hash (64 hex chars)."""
    assert len(value) == 64, f"Expected 64 hex chars, got {len(value)}: {value}"
    assert all(c in "0123456789abcdef" for c in value), f"Invalid hex in: {value}"


# =============================================================================
# Schema Tests (8 classes)
# =============================================================================


class TestCivilizationContinuityReplaySchema:
    """Schema 1: CivilizationContinuityReplay"""

    def test_default_construction(self):
        obj = CivilizationContinuityReplay()
        assert obj.replay_id.startswith(PREFIX)
        assert obj.replay_integrity == 100.0
        assert obj.replay_verified is False
        assert obj.continuity_snapshot_hash == ""
        assert obj.replay_sequence == []

    def test_full_construction(self):
        obj = CivilizationContinuityReplay(
            replay_id=f"{PREFIX}-CCR-abc12345",
            continuity_snapshot_hash="a" * 64,
            replay_sequence=["step1", "step2"],
            replay_integrity=95.5,
            replay_verified=True,
        )
        assert obj.replay_integrity == 95.5
        assert obj.replay_verified is True
        assert len(obj.replay_sequence) == 2

    def test_serialization_roundtrip(self):
        obj = CivilizationContinuityReplay(
            continuity_snapshot_hash="b" * 64,
            replay_sequence=["s1"],
            replay_verified=True,
        )
        dumped = obj.model_dump()
        loaded = CivilizationContinuityReplay(**dumped)
        assert loaded.replay_verified == obj.replay_verified
        assert loaded.replay_sequence == obj.replay_sequence


class TestConstitutionalFutureReplaySchema:
    """Schema 2: ConstitutionalFutureReplay"""

    def test_default_construction(self):
        obj = ConstitutionalFutureReplay()
        assert obj.replay_id.startswith(PREFIX)
        assert obj.future_scenario == ""
        assert obj.constitutional_trajectory == []
        assert obj.branching_factor == 1
        assert obj.future_replay_fidelity == 100.0

    def test_full_construction(self):
        obj = ConstitutionalFutureReplay(
            future_scenario="interstellar_democracy",
            constitutional_trajectory=["phase1", "phase2", "phase3"],
            branching_factor=5,
            future_replay_fidelity=92.0,
        )
        assert obj.branching_factor == 5
        assert len(obj.constitutional_trajectory) == 3


class TestEcosystemSurvivabilitySimulationSchema:
    """Schema 3: EcosystemSurvivabilitySimulation"""

    def test_default_construction(self):
        obj = EcosystemSurvivabilitySimulation()
        assert obj.simulation_id.startswith(PREFIX)
        assert obj.ecosystem_config == {}
        assert obj.survivability_trajectory == []
        assert obj.simulation_steps == 0
        assert obj.survival_probability == 0.0


class TestGovernanceImmortalitySimulationSchema:
    """Schema 4: GovernanceImmortalitySimulation"""

    def test_default_construction(self):
        obj = GovernanceImmortalitySimulation()
        assert obj.simulation_id.startswith(PREFIX)
        assert obj.governance_model == ""
        assert obj.immortality_timeline == []
        assert obj.institutional_decay_rate == 0.0
        assert obj.immortality_score == 0.0


class TestLongHorizonDeterministicReplaySchema:
    """Schema 5: LongHorizonDeterministicReplay"""

    def test_default_construction(self):
        obj = LongHorizonDeterministicReplay()
        assert obj.replay_id.startswith(PREFIX)
        assert obj.horizon_years == 0.0
        assert obj.replay_state_hash == ""
        assert obj.determinism_verified is False
        assert obj.horizon_fidelity == 100.0


class TestExistentialStressTestSchema:
    """Schema 6: ExistentialStressTest"""

    def test_default_construction(self):
        obj = ExistentialStressTest()
        assert obj.stress_id.startswith(PREFIX)
        assert obj.stress_scenarios == []
        assert obj.breaking_point_detected is False
        assert obj.recovery_potential == 0.0
        assert obj.stress_resilience == 0.0


class TestContinuityResilienceScoreSchema:
    """Schema 7: ContinuityResilienceScore"""

    def test_default_construction(self):
        obj = ContinuityResilienceScore()
        assert obj.resilience_id.startswith(PREFIX)
        assert obj.continuity_strength == 0.0
        assert obj.adaptation_speed == 0.0
        assert obj.recovery_capacity == 0.0
        assert obj.overall_continuity_resilience == 0.0


class TestContinuumSimulationReportSchema:
    """Schema 8: ContinuumSimulationReport"""

    def test_default_construction(self):
        obj = ContinuumSimulationReport()
        assert obj.report_id.startswith(PREFIX)
        assert obj.continuity_replays == []
        assert obj.constitutional_replays == []
        assert obj.ecosystem_simulations == []
        assert obj.immortality_simulations == []
        assert obj.horizon_replays == []
        assert obj.stress_tests == []
        assert obj.resilience_score is None
        assert obj.overall_simulation_score == 0.0

    def test_with_resilience_score(self):
        rs = ContinuityResilienceScore(
            continuity_strength=0.9,
            adaptation_speed=0.8,
            recovery_capacity=0.85,
        )
        obj = ContinuumSimulationReport(
            resilience_score=rs,
            overall_simulation_score=87.5,
            summary="All systems nominal.",
        )
        assert obj.resilience_score is not None
        assert obj.resilience_score.continuity_strength == 0.9
        assert obj.summary == "All systems nominal."


# =============================================================================
# Component Engine Tests — CivilizationContinuityReplayEngine
# =============================================================================


class TestCivilizationContinuityReplayEngine:
    """Component 1: CivilizationContinuityReplayEngine"""

    def test_replay_default(self):
        engine = CivilizationContinuityReplayEngine()
        result = engine.replay()
        assert "continuity_snapshot_hash" in result
        assert_valid_sha256(result["continuity_snapshot_hash"])
        assert result["replay_integrity"] == 100.0
        assert result["replay_verified"] is True
        assert isinstance(result["replay_sequence"], list)

    def test_replay_custom_data(self):
        engine = CivilizationContinuityReplayEngine()
        result = engine.replay(
            {"snapshot": {"civ": "test"}, "sequence": ["s1", "s2"], "fidelity": 88.0},
            seed=100,
        )
        assert result["replay_integrity"] == 88.0
        assert result["replay_sequence"] == ["s1", "s2"]

    def test_replay_determinism_same_input_same_hash(self):
        """CRITICAL: same input must produce same SHA-256 hash."""
        engine = CivilizationContinuityReplayEngine()
        input_data = {"snapshot": {"key": "deterministic"}, "sequence": ["a", "b", "c"]}
        result1 = engine.replay(input_data, seed=42)
        result2 = engine.replay(input_data, seed=42)
        assert result1["continuity_snapshot_hash"] == result2["continuity_snapshot_hash"]
        assert result1["replay_integrity"] == result2["replay_integrity"]
        assert result1["replay_verified"] == result2["replay_verified"]

    def test_replay_different_input_different_hash(self):
        engine = CivilizationContinuityReplayEngine()
        result1 = engine.replay({"snapshot": {"key": "A"}}, seed=42)
        result2 = engine.replay({"snapshot": {"key": "B"}}, seed=42)
        assert result1["continuity_snapshot_hash"] != result2["continuity_snapshot_hash"]

    def test_to_schema(self):
        engine = CivilizationContinuityReplayEngine()
        result = engine.replay({"snapshot": {"civ": "terra"}}, seed=7)
        schema = engine.to_schema(result)
        assert isinstance(schema, CivilizationContinuityReplay)
        assert schema.replay_id.startswith(f"{PREFIX}-CCR-")
        assert_valid_sha256(schema.continuity_snapshot_hash)


# =============================================================================
# Component Engine Tests — ConstitutionalFutureReplayEngine
# =============================================================================


class TestConstitutionalFutureReplayEngine:
    """Component 2: ConstitutionalFutureReplayEngine"""

    def test_replay_default(self):
        engine = ConstitutionalFutureReplayEngine()
        result = engine.replay()
        assert result["future_scenario"] == "default_interstellar_governance"
        assert len(result["constitutional_trajectory"]) > 0
        assert result["branching_factor"] == 1
        assert result["future_replay_fidelity"] == 100.0

    def test_replay_determinism_same_input_same_output(self):
        engine = ConstitutionalFutureReplayEngine()
        data = {"future_scenario": "test_scenario", "trajectory": ["t1", "t2"], "branching_factor": 3}
        result1 = engine.replay(data, seed=42)
        result2 = engine.replay(data, seed=42)
        assert result1["constitutional_trajectory"] == result2["constitutional_trajectory"]
        assert result1["branching_factor"] == result2["branching_factor"]
        assert result1["future_replay_fidelity"] == result2["future_replay_fidelity"]

    def test_to_schema(self):
        engine = ConstitutionalFutureReplayEngine()
        result = engine.replay({"future_scenario": "galactic_senate"}, seed=3)
        schema = engine.to_schema(result)
        assert isinstance(schema, ConstitutionalFutureReplay)
        assert schema.replay_id.startswith(f"{PREFIX}-CFR-")
        assert schema.future_scenario == "galactic_senate"


# =============================================================================
# Component Engine Tests — EcosystemSurvivabilitySimulator
# =============================================================================


class TestEcosystemSurvivabilitySimulator:
    """Component 3: EcosystemSurvivabilitySimulator"""

    def test_simulate_default(self):
        simulator = EcosystemSurvivabilitySimulator()
        result = simulator.simulate()
        assert len(result["survivability_trajectory"]) == 10
        assert result["simulation_steps"] == 10
        assert 0.0 <= result["survival_probability"] <= 1.0

    def test_simulate_determinism_same_input_same_output(self):
        simulator = EcosystemSurvivabilitySimulator()
        config = {"ecosystem_config": {"species": 500}, "simulation_steps": 8, "base_probability": 0.9}
        result1 = simulator.simulate(config, seed=42)
        result2 = simulator.simulate(config, seed=42)
        assert result1["survival_probability"] == result2["survival_probability"]
        assert result1["survivability_trajectory"] == result2["survivability_trajectory"]

    def test_to_schema(self):
        simulator = EcosystemSurvivabilitySimulator()
        result = simulator.simulate({"simulation_steps": 5}, seed=1)
        schema = simulator.to_schema(result)
        assert isinstance(schema, EcosystemSurvivabilitySimulation)
        assert schema.simulation_id.startswith(f"{PREFIX}-ESS-")
        assert schema.simulation_steps == 5


# =============================================================================
# Component Engine Tests — GovernanceImmortalitySimulator
# =============================================================================


class TestGovernanceImmortalitySimulator:
    """Component 4: GovernanceImmortalitySimulator"""

    def test_simulate_default(self):
        simulator = GovernanceImmortalitySimulator()
        result = simulator.simulate()
        assert result["governance_model"] == "interstellar_democracy"
        assert len(result["immortality_timeline"]) == 12
        assert 0.0 <= result["immortality_score"] <= 100.0

    def test_simulate_determinism_same_input_same_output(self):
        simulator = GovernanceImmortalitySimulator()
        data = {"governance_model": "test_model", "timeline_length": 6, "base_score": 90.0}
        result1 = simulator.simulate(data, seed=42)
        result2 = simulator.simulate(data, seed=42)
        assert result1["immortality_score"] == result2["immortality_score"]
        assert result1["immortality_timeline"] == result2["immortality_timeline"]

    def test_to_schema(self):
        simulator = GovernanceImmortalitySimulator()
        result = simulator.simulate({"governance_model": "direct_democracy"}, seed=2)
        schema = simulator.to_schema(result)
        assert isinstance(schema, GovernanceImmortalitySimulation)
        assert schema.simulation_id.startswith(f"{PREFIX}-GIS-")
        assert schema.governance_model == "direct_democracy"


# =============================================================================
# Component Engine Tests — LongHorizonDeterministicReplayEngine
# =============================================================================


class TestLongHorizonDeterministicReplayEngine:
    """Component 5: LongHorizonDeterministicReplayEngine"""

    def test_replay_default(self):
        engine = LongHorizonDeterministicReplayEngine()
        result = engine.replay()
        assert result["horizon_years"] == 1000.0
        assert_valid_sha256(result["replay_state_hash"])
        assert result["determinism_verified"] is True
        assert result["horizon_fidelity"] == 100.0

    def test_replay_determinism_same_input_same_hash(self):
        engine = LongHorizonDeterministicReplayEngine()
        state = {"civ": "interstellar", "population": 5e9}
        result1 = engine.replay({"state": state, "horizon_years": 5000}, seed=42)
        result2 = engine.replay({"state": state, "horizon_years": 5000}, seed=42)
        assert result1["replay_state_hash"] == result2["replay_state_hash"]
        assert result1["determinism_verified"] == result2["determinism_verified"]

    def test_to_schema(self):
        engine = LongHorizonDeterministicReplayEngine()
        result = engine.replay({"horizon_years": 10000}, seed=99)
        schema = engine.to_schema(result)
        assert isinstance(schema, LongHorizonDeterministicReplay)
        assert schema.replay_id.startswith(f"{PREFIX}-LHR-")
        assert schema.horizon_years == 10000.0


# =============================================================================
# Component Engine Tests — ExistentialStressTester
# =============================================================================


class TestExistentialStressTester:
    """Component 6: ExistentialStressTester"""

    def test_test_default(self):
        tester = ExistentialStressTester()
        result = tester.test()
        assert len(result["stress_scenarios"]) == 5
        assert isinstance(result["breaking_point_detected"], bool)
        assert 0.0 <= result["recovery_potential"] <= 1.0
        assert 0.0 <= result["stress_resilience"] <= 100.0

    def test_test_determinism_same_input_same_output(self):
        tester = ExistentialStressTester()
        scenarios = ["scenario_a", "scenario_b", "scenario_c"]
        result1 = tester.test({"stress_scenarios": scenarios}, seed=42)
        result2 = tester.test({"stress_scenarios": scenarios}, seed=42)
        assert result1["recovery_potential"] == result2["recovery_potential"]
        assert result1["stress_resilience"] == result2["stress_resilience"]
        assert result1["breaking_point_detected"] == result2["breaking_point_detected"]

    def test_to_schema(self):
        tester = ExistentialStressTester()
        result = tester.test({"stress_scenarios": ["nova"]}, seed=5)
        schema = tester.to_schema(result)
        assert isinstance(schema, ExistentialStressTest)
        assert schema.stress_id.startswith(f"{PREFIX}-EST-")
        assert schema.stress_scenarios == ["nova"]


# =============================================================================
# Component Engine Tests — ContinuityResilienceScorer
# =============================================================================


class TestContinuityResilienceScorer:
    """Component 7: ContinuityResilienceScorer"""

    def test_score_default(self):
        scorer = ContinuityResilienceScorer()
        result = scorer.score()
        assert result["continuity_strength"] == 0.88
        assert result["adaptation_speed"] == 0.74
        assert result["recovery_capacity"] == 0.82
        assert 0.0 <= result["overall_continuity_resilience"] <= 1.0

    def test_score_custom(self):
        scorer = ContinuityResilienceScorer()
        result = scorer.score({
            "continuity_strength": 0.95,
            "adaptation_speed": 0.80,
            "recovery_capacity": 0.90,
        })
        expected = 0.95 * 0.4 + 0.80 * 0.3 + 0.90 * 0.3
        assert result["overall_continuity_resilience"] == round(expected, 6)

    def test_to_schema(self):
        scorer = ContinuityResilienceScorer()
        result = scorer.score({"continuity_strength": 0.7, "adaptation_speed": 0.6, "recovery_capacity": 0.8})
        schema = scorer.to_schema(result)
        assert isinstance(schema, ContinuityResilienceScore)
        assert schema.resilience_id.startswith(f"{PREFIX}-CRS-")
        assert schema.continuity_strength == 0.7


# =============================================================================
# Engine Tests — ContinuumSimulationEngine
# =============================================================================


class TestContinuumSimulationEngine:
    """Engine singleton tests"""

    def test_singleton_returns_same_instance(self):
        ContinuumSimulationEngine.reset_instance()
        e1 = ContinuumSimulationEngine.get_instance()
        e2 = ContinuumSimulationEngine.get_instance()
        assert e1 is e2

    def test_reset_instance_creates_new(self):
        ContinuumSimulationEngine.reset_instance()
        e1 = ContinuumSimulationEngine.get_instance()
        ContinuumSimulationEngine.reset_instance()
        e2 = ContinuumSimulationEngine.get_instance()
        assert e1 is not e2

    def test_assess_empty_data(self):
        ContinuumSimulationEngine.reset_instance()
        engine = ContinuumSimulationEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, ContinuumSimulationReport)
        assert report.report_id.startswith(PREFIX)
        assert report.overall_simulation_score == 100.0
        assert report.summary == "No continuum simulation data available"

    def test_assess_full_data(self):
        ContinuumSimulationEngine.reset_instance()
        engine = ContinuumSimulationEngine.get_instance()
        data = {
            "seed": 123,
            "continuity_data": {"snapshot": {"civ": "terra"}, "sequence": ["s1"]},
            "constitutional_data": {"future_scenario": "galactic", "branching_factor": 3},
            "ecosystem_data": {"simulation_steps": 5, "base_probability": 0.9},
            "immortality_data": {"governance_model": "hive_mind", "timeline_length": 8},
            "horizon_data": {"horizon_years": 5000, "state": {"pop": 1e10}},
            "stress_data": {"stress_scenarios": ["q_nova", "rogue_ai"]},
            "resilience_data": {"continuity_strength": 0.88, "adaptation_speed": 0.76, "recovery_capacity": 0.82},
        }
        report = engine.assess(data)
        assert isinstance(report, ContinuumSimulationReport)
        assert len(report.continuity_replays) == 1
        assert len(report.constitutional_replays) == 1
        assert len(report.ecosystem_simulations) == 1
        assert len(report.immortality_simulations) == 1
        assert len(report.horizon_replays) == 1
        assert len(report.stress_tests) == 1
        assert report.resilience_score is not None
        assert report.overall_simulation_score > 0.0

    def test_assess_determinism_same_data_same_report_score(self):
        ContinuumSimulationEngine.reset_instance()
        data = {
            "seed": 42,
            "continuity_data": {"snapshot": {"key": "det"}, "sequence": ["a"]},
            "constitutional_data": {"future_scenario": "det_test"},
            "ecosystem_data": {"simulation_steps": 3},
            "immortality_data": {"timeline_length": 4},
            "horizon_data": {"horizon_years": 1000},
            "stress_data": {"stress_scenarios": ["test"]},
            "resilience_data": {"continuity_strength": 0.9, "adaptation_speed": 0.8, "recovery_capacity": 0.85},
        }
        engine1 = ContinuumSimulationEngine.get_instance()
        report1 = engine1.assess(data)

        ContinuumSimulationEngine.reset_instance()
        engine2 = ContinuumSimulationEngine.get_instance()
        report2 = engine2.assess(data)

        assert report1.overall_simulation_score == report2.overall_simulation_score


# =============================================================================
# Reporter Tests — ContinuumSimulationReporter
# =============================================================================


class TestContinuumSimulationReporter:
    """Reporter tests"""

    @staticmethod
    def _make_sample_report() -> ContinuumSimulationReport:
        ContinuumSimulationEngine.reset_instance()
        engine = ContinuumSimulationEngine.get_instance()
        return engine.assess({
            "seed": 42,
            "continuity_data": {"snapshot": {"key": "val"}, "sequence": ["s1"]},
            "constitutional_data": {"future_scenario": "test"},
            "ecosystem_data": {"simulation_steps": 3},
            "immortality_data": {"timeline_length": 4},
            "horizon_data": {"horizon_years": 2000},
            "stress_data": {"stress_scenarios": ["test"]},
            "resilience_data": {"continuity_strength": 0.9, "adaptation_speed": 0.8, "recovery_capacity": 0.85},
        })

    def test_export_json(self, tmp_path):
        output_dir = str(tmp_path / "test_reports")
        reporter = ContinuumSimulationReporter(output_dir=output_dir)
        report = self._make_sample_report()
        path = reporter.export_json(report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.loads(f.read())
        assert "report_id" in data
        assert "overall_simulation_score" in data

    def test_export_markdown(self, tmp_path):
        output_dir = str(tmp_path / "test_reports")
        reporter = ContinuumSimulationReporter(output_dir=output_dir)
        report = self._make_sample_report()
        path = reporter.export_markdown(report)
        assert os.path.exists(path)
        content = open(path, "r", encoding="utf-8").read()
        assert "Continuum Simulation Report" in content
        assert report.report_id in content

    def test_export_html(self, tmp_path):
        output_dir = str(tmp_path / "test_reports")
        reporter = ContinuumSimulationReporter(output_dir=output_dir)
        report = self._make_sample_report()
        path = reporter.export_html(report)
        assert os.path.exists(path)
        content = open(path, "r", encoding="utf-8").read()
        assert "<html" in content
        assert report.report_id in content
