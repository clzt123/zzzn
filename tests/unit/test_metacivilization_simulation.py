from __future__ import annotations

import json
import os
import tempfile
import threading
from datetime import datetime

import pytest

from simulation.metacivilization.schemas import (
    PREFIX,
    ConstitutionalImmortalitySimulation,
    CivilizationInheritanceReplay,
    LongHorizonDeterministicContinuity,
    MetaCivilizationSimulationReport,
    MetaGovernanceFutureModel,
    SovereigntySurvivabilityStressTest,
    TranscendentCivilizationReplay,
    TranscendenceResilienceScore,
)
from simulation.metacivilization.civilization_replay import (
    TranscendentCivilizationReplayEngine,
)
from simulation.metacivilization.constitutional_immortality import (
    ConstitutionalImmortalitySimulator,
)
from simulation.metacivilization.meta_governance_future import (
    MetaGovernanceFutureModelEngine,
)
from simulation.metacivilization.inheritance_replay import (
    CivilizationInheritanceReplayEngine,
)
from simulation.metacivilization.long_horizon_continuity import (
    LongHorizonDeterministicContinuityEngine,
)
from simulation.metacivilization.survivability_stress import (
    SovereigntySurvivabilityStressTester,
)
from simulation.metacivilization.resilience_scorer import (
    TranscendenceResilienceScorer,
)
from simulation.metacivilization.engine import (
    MetaCivilizationSimulationEngine,
)
from simulation.metacivilization.reporter import (
    MetaCivilizationSimulationReporter,
)


# ---------------------------------------------------------------------------
# Schema tests
# ---------------------------------------------------------------------------

class TestTranscendentCivilizationReplay:
    def test_creation_defaults(self) -> None:
        obj = TranscendentCivilizationReplay()
        assert obj.replay_id.startswith("SIMM-TCR-")
        assert obj.civilization_snapshot_hash == ""
        assert obj.replay_sequence == []
        assert obj.replay_integrity == 0.0
        assert obj.determinism_verified is False

    def test_creation_with_values(self) -> None:
        obj = TranscendentCivilizationReplay(
            replay_id="SIMM-TCR-abcdef01",
            civilization_snapshot_hash="abc123",
            replay_sequence=["hash1", "hash2"],
            replay_integrity=1.0,
            determinism_verified=True,
        )
        assert obj.replay_id == "SIMM-TCR-abcdef01"
        assert obj.civilization_snapshot_hash == "abc123"
        assert len(obj.replay_sequence) == 2
        assert obj.replay_integrity == 1.0
        assert obj.determinism_verified is True


class TestConstitutionalImmortalitySimulation:
    def test_creation_defaults(self) -> None:
        obj = ConstitutionalImmortalitySimulation()
        assert obj.simulation_id.startswith("SIMM-CIS-")
        assert obj.immortality_scenarios == []
        assert obj.simulation_steps == 0
        assert obj.immortality_probability == 0.0
        assert obj.simulation_fidelity == 0.0

    def test_creation_with_values(self) -> None:
        obj = ConstitutionalImmortalitySimulation(
            simulation_id="SIMM-CIS-test0001",
            immortality_scenarios=["scenario_a"],
            simulation_steps=100,
            immortality_probability=0.8,
            simulation_fidelity=0.9,
        )
        assert obj.simulation_id == "SIMM-CIS-test0001"
        assert obj.simulation_steps == 100
        assert obj.immortality_probability == 0.8


class TestMetaGovernanceFutureModel:
    def test_creation_defaults(self) -> None:
        obj = MetaGovernanceFutureModel()
        assert obj.model_id.startswith("SIMM-MGF-")
        assert obj.governance_trajectories == []
        assert obj.branching_factor == 0
        assert obj.model_confidence == 0.0

    def test_creation_with_values(self) -> None:
        obj = MetaGovernanceFutureModel(
            model_id="SIMM-MGF-0000abcd",
            governance_trajectories=["t1", "t2"],
            branching_factor=5,
            model_confidence=0.75,
            horizon_coverage_years=500.0,
        )
        assert obj.branching_factor == 5
        assert obj.horizon_coverage_years == 500.0


class TestCivilizationInheritanceReplay:
    def test_creation_defaults(self) -> None:
        obj = CivilizationInheritanceReplay()
        assert obj.replay_id.startswith("SIMM-CIR-")
        assert obj.inheritance_chain == []
        assert obj.inheritance_depth == 0
        assert obj.replay_accuracy == 0.0
        assert obj.lineage_preserved is False


class TestLongHorizonDeterministicContinuity:
    def test_creation_defaults(self) -> None:
        obj = LongHorizonDeterministicContinuity()
        assert obj.continuity_id.startswith("SIMM-LDC-")
        assert obj.horizon_timeline == []
        assert obj.continuity_state_hash == ""
        assert obj.determinism_score == 0.0
        assert obj.horizon_verified is False


class TestSovereigntySurvivabilityStressTest:
    def test_creation_defaults(self) -> None:
        obj = SovereigntySurvivabilityStressTest()
        assert obj.stress_id.startswith("SIMM-SSS-")
        assert obj.stress_scenarios == []
        assert obj.breaking_point_detected is False
        assert obj.recovery_potential == 0.0
        assert obj.stress_resilience_index == 0.0


class TestTranscendenceResilienceScore:
    def test_creation_defaults(self) -> None:
        obj = TranscendenceResilienceScore()
        assert obj.resilience_id.startswith("SIMM-TRS-")
        assert obj.transcendence_capacity == 0.0
        assert obj.adaptation_velocity == 0.0
        assert obj.recovery_readiness == 0.0
        assert obj.overall_transcendence_resilience == 0.0


class TestMetaCivilizationSimulationReport:
    def test_creation_defaults(self) -> None:
        obj = MetaCivilizationSimulationReport()
        assert obj.report_id.startswith("SIMM-")
        assert isinstance(obj.generated_at, datetime)
        assert obj.overall_simulation_score == 0.0
        assert obj.summary == ""
        assert obj.transcendent_civilization_replay is None

    def test_accepts_sub_models(self) -> None:
        tcr = TranscendentCivilizationReplay(
            replay_id="SIMM-TCR-x",
            civilization_snapshot_hash="h",
            replay_sequence=["a"],
            replay_integrity=1.0,
            determinism_verified=True,
        )
        cis = ConstitutionalImmortalitySimulation(
            simulation_id="SIMM-CIS-x",
            immortality_scenarios=["s"],
            simulation_steps=10,
            immortality_probability=0.5,
            simulation_fidelity=0.9,
        )
        obj = MetaCivilizationSimulationReport(
            transcendent_civilization_replay=tcr,
            constitutional_immortality=cis,
            overall_simulation_score=0.85,
            summary="All good.",
        )
        assert obj.transcendent_civilization_replay is not None
        assert obj.transcendent_civilization_replay.replay_id == "SIMM-TCR-x"
        assert obj.constitutional_immortality is not None
        assert obj.constitutional_immortality.simulation_id == "SIMM-CIS-x"
        assert obj.overall_simulation_score == 0.85


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

class TestPrefix:
    def test_prefix_is_simm(self) -> None:
        assert PREFIX == "SIMM"


class TestDefaultFieldFactories:
    def test_list_fields_are_distinct_per_instance(self) -> None:
        """Mutable defaults must use Field(default_factory=list) not Field(default=[])."""
        a = TranscendentCivilizationReplay()
        b = TranscendentCivilizationReplay()
        a.replay_sequence.append("test_hash")
        assert len(b.replay_sequence) == 0

    def test_id_field_uses_default_factory(self) -> None:
        a = TranscendentCivilizationReplay()
        b = TranscendentCivilizationReplay()
        assert a.replay_id != b.replay_id


# ---------------------------------------------------------------------------
# Component: TranscendentCivilizationReplayEngine
# ---------------------------------------------------------------------------

class TestTranscendentCivilizationReplayEngine:
    def test_run_with_defaults(self) -> None:
        engine = TranscendentCivilizationReplayEngine()
        result = engine.run()
        assert "replay_id" in result
        assert "civilization_snapshot_hash" in result
        assert "replay_sequence" in result
        assert "replay_integrity" in result
        assert "determinism_verified" in result
        assert result["replay_id"].startswith("SIMM-TCR-")
        assert result["replay_integrity"] == 1.0
        assert result["determinism_verified"] is True

    def test_run_with_custom_snapshots(self) -> None:
        engine = TranscendentCivilizationReplayEngine({
            "snapshots": ["alpha", "bravo", "charlie"]
        })
        result = engine.run()
        assert len(result["replay_sequence"]) == 3
        assert result["replay_integrity"] == 1.0

    def test_to_schema_returns_correct_type(self) -> None:
        engine = TranscendentCivilizationReplayEngine()
        result = engine.run()
        schema_obj = engine.to_schema(result)
        assert isinstance(schema_obj, TranscendentCivilizationReplay)
        assert schema_obj.replay_id == result["replay_id"]
        assert schema_obj.replay_integrity == result["replay_integrity"]

    def test_deterministic_hash_same_input(self) -> None:
        snapshots = ["a", "b", "c"]
        e1 = TranscendentCivilizationReplayEngine({"snapshots": snapshots})
        r1 = e1.run()
        e2 = TranscendentCivilizationReplayEngine({"snapshots": snapshots})
        r2 = e2.run()
        assert r1["replay_sequence"] == r2["replay_sequence"]
        assert r1["civilization_snapshot_hash"] == r2["civilization_snapshot_hash"]
        assert r1["replay_integrity"] == r2["replay_integrity"]


# ---------------------------------------------------------------------------
# Component: ConstitutionalImmortalitySimulator
# ---------------------------------------------------------------------------

class TestConstitutionalImmortalitySimulator:
    def test_run_with_defaults(self) -> None:
        engine = ConstitutionalImmortalitySimulator()
        result = engine.run()
        assert result["simulation_id"].startswith("SIMM-CIS-")
        assert len(result["immortality_scenarios"]) > 0
        assert result["simulation_steps"] > 0
        assert 0.0 <= result["immortality_probability"] <= 1.0

    def test_to_schema(self) -> None:
        engine = ConstitutionalImmortalitySimulator()
        result = engine.run()
        schema_obj = engine.to_schema(result)
        assert isinstance(schema_obj, ConstitutionalImmortalitySimulation)
        assert schema_obj.simulation_id == result["simulation_id"]


# ---------------------------------------------------------------------------
# Component: MetaGovernanceFutureModelEngine
# ---------------------------------------------------------------------------

class TestMetaGovernanceFutureModelEngine:
    def test_run_with_defaults(self) -> None:
        engine = MetaGovernanceFutureModelEngine()
        result = engine.run()
        assert result["model_id"].startswith("SIMM-MGF-")
        assert len(result["governance_trajectories"]) > 0
        assert result["branching_factor"] > 0
        assert 0.0 <= result["model_confidence"] <= 1.0

    def test_to_schema(self) -> None:
        engine = MetaGovernanceFutureModelEngine()
        result = engine.run()
        schema_obj = engine.to_schema(result)
        assert isinstance(schema_obj, MetaGovernanceFutureModel)
        assert schema_obj.model_id == result["model_id"]
        assert schema_obj.horizon_coverage_years == result["horizon_coverage_years"]


# ---------------------------------------------------------------------------
# Component: CivilizationInheritanceReplayEngine
# ---------------------------------------------------------------------------

class TestCivilizationInheritanceReplayEngine:
    def test_run_with_defaults(self) -> None:
        engine = CivilizationInheritanceReplayEngine()
        result = engine.run()
        assert result["replay_id"].startswith("SIMM-CIR-")
        assert len(result["inheritance_chain"]) > 0
        assert result["replay_accuracy"] == 1.0
        assert result["lineage_preserved"] is True

    def test_to_schema(self) -> None:
        engine = CivilizationInheritanceReplayEngine()
        result = engine.run()
        schema_obj = engine.to_schema(result)
        assert isinstance(schema_obj, CivilizationInheritanceReplay)
        assert schema_obj.inheritance_depth == result["inheritance_depth"]

    def test_deterministic_hash_chain(self) -> None:
        lineages = ["ancient", "classical", "modern"]
        e1 = CivilizationInheritanceReplayEngine({"lineages": lineages})
        r1 = e1.run()
        e2 = CivilizationInheritanceReplayEngine({"lineages": lineages})
        r2 = e2.run()
        assert r1["inheritance_chain"] == r2["inheritance_chain"]
        assert r1["replay_accuracy"] == r2["replay_accuracy"]


# ---------------------------------------------------------------------------
# Component: LongHorizonDeterministicContinuityEngine
# ---------------------------------------------------------------------------

class TestLongHorizonDeterministicContinuityEngine:
    def test_run_with_defaults(self) -> None:
        engine = LongHorizonDeterministicContinuityEngine()
        result = engine.run()
        assert result["continuity_id"].startswith("SIMM-LDC-")
        assert len(result["horizon_timeline"]) > 0
        assert result["determinism_score"] == 1.0
        assert result["horizon_verified"] is True

    def test_to_schema(self) -> None:
        engine = LongHorizonDeterministicContinuityEngine()
        result = engine.run()
        schema_obj = engine.to_schema(result)
        assert isinstance(schema_obj, LongHorizonDeterministicContinuity)
        assert schema_obj.continuity_state_hash == result["continuity_state_hash"]

    def test_deterministic_replay(self) -> None:
        timeline = ["event_a", "event_b", "event_c"]
        e1 = LongHorizonDeterministicContinuityEngine({"timeline": timeline})
        r1 = e1.run()
        e2 = LongHorizonDeterministicContinuityEngine({"timeline": timeline})
        r2 = e2.run()
        assert r1["continuity_state_hash"] == r2["continuity_state_hash"]
        assert r1["horizon_timeline"] == r2["horizon_timeline"]
        assert r1["determinism_score"] == r2["determinism_score"]


# ---------------------------------------------------------------------------
# Component: SovereigntySurvivabilityStressTester
# ---------------------------------------------------------------------------

class TestSovereigntySurvivabilityStressTester:
    def test_run_with_defaults(self) -> None:
        engine = SovereigntySurvivabilityStressTester()
        result = engine.run()
        assert result["stress_id"].startswith("SIMM-SSS-")
        assert len(result["stress_scenarios"]) > 0
        assert 0.0 <= result["recovery_potential"] <= 1.0
        assert 0.0 <= result["stress_resilience_index"] <= 1.0

    def test_to_schema(self) -> None:
        engine = SovereigntySurvivabilityStressTester()
        result = engine.run()
        schema_obj = engine.to_schema(result)
        assert isinstance(schema_obj, SovereigntySurvivabilityStressTest)
        assert schema_obj.stress_resilience_index == result["stress_resilience_index"]


# ---------------------------------------------------------------------------
# Component: TranscendenceResilienceScorer
# ---------------------------------------------------------------------------

class TestTranscendenceResilienceScorer:
    def test_run_with_defaults(self) -> None:
        engine = TranscendenceResilienceScorer()
        result = engine.run()
        assert result["resilience_id"].startswith("SIMM-TRS-")
        assert 0.0 <= result["transcendence_capacity"] <= 1.0
        assert 0.0 <= result["adaptation_velocity"] <= 1.0
        assert 0.0 <= result["recovery_readiness"] <= 1.0
        assert 0.0 <= result["overall_transcendence_resilience"] <= 1.0

    def test_to_schema(self) -> None:
        engine = TranscendenceResilienceScorer()
        result = engine.run()
        schema_obj = engine.to_schema(result)
        assert isinstance(schema_obj, TranscendenceResilienceScore)
        expected_overall = result["overall_transcendence_resilience"]
        assert schema_obj.overall_transcendence_resilience == expected_overall


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestMetaCivilizationSimulationEngine:
    def test_engine_is_singleton(self) -> None:
        e1 = MetaCivilizationSimulationEngine()
        e2 = MetaCivilizationSimulationEngine()
        assert e1 is e2

    def test_engine_reset_instance(self) -> None:
        MetaCivilizationSimulationEngine.reset_instance()
        e1 = MetaCivilizationSimulationEngine()
        MetaCivilizationSimulationEngine.reset_instance()
        e2 = MetaCivilizationSimulationEngine()
        assert e1 is not e2

    def test_engine_thread_safety(self) -> None:
        MetaCivilizationSimulationEngine.reset_instance()
        instances: list[MetaCivilizationSimulationEngine] = []

        def get_instance() -> None:
            instances.append(MetaCivilizationSimulationEngine())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for instance in instances:
            assert instance is first

    def test_assess_with_empty_data(self) -> None:
        engine = MetaCivilizationSimulationEngine()
        report = engine.assess()
        assert isinstance(report, MetaCivilizationSimulationReport)
        assert report.report_id.startswith("SIMM-")
        assert 0.0 <= report.overall_simulation_score <= 1.0
        assert len(report.summary) > 0

    def test_assess_with_full_data(self) -> None:
        engine = MetaCivilizationSimulationEngine()
        data = {
            "snapshots": ["s1", "s2", "s3"],
            "immortality_scenarios": ["sc1", "sc2"],
            "immortality_steps": 50,
            "immortality_fidelity": 0.9,
            "governance_trajectories": ["t1", "t2"],
            "governance_branching": 4,
            "governance_horizon": 400.0,
            "inheritance_lineages": ["l1", "l2", "l3"],
            "continuity_timeline": ["e1", "e2", "e3", "e4"],
            "stress_scenarios": ["ss1", "ss2"],
            "stress_breaking": False,
            "stress_recovery": 0.8,
            "resilience_capacity": 0.85,
            "resilience_velocity": 0.7,
            "resilience_readiness": 0.8,
        }
        report = engine.assess(data)
        assert report.transcendent_civilization_replay is not None
        assert report.constitutional_immortality is not None
        assert report.meta_governance_future is not None
        assert report.civilization_inheritance is not None
        assert report.long_horizon_continuity is not None
        assert report.sovereignty_survivability is not None
        assert report.transcendence_resilience is not None

    def test_assess_determinism_with_seed(self) -> None:
        MetaCivilizationSimulationEngine.reset_instance()
        engine1 = MetaCivilizationSimulationEngine()
        engine2 = MetaCivilizationSimulationEngine()

        data = {"seed": 12345}
        report1 = engine1.assess(data)
        MetaCivilizationSimulationEngine.reset_instance()
        engine3 = MetaCivilizationSimulationEngine()
        report2 = engine3.assess(data)

        assert report1.overall_simulation_score == report2.overall_simulation_score
        cr1 = report1.transcendent_civilization_replay
        cr2 = report2.transcendent_civilization_replay
        assert cr1 is not None
        assert cr2 is not None
        assert cr1.replay_sequence == cr2.replay_sequence
        assert cr1.civilization_snapshot_hash == cr2.civilization_snapshot_hash

        cir1 = report1.civilization_inheritance
        cir2 = report2.civilization_inheritance
        assert cir1 is not None
        assert cir2 is not None
        assert cir1.inheritance_chain == cir2.inheritance_chain


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestMetaCivilizationSimulationReporter:
    def setup_method(self) -> None:
        MetaCivilizationSimulationEngine.reset_instance()
        engine = MetaCivilizationSimulationEngine()
        self.report = engine.assess({
            "snapshots": ["alpha", "beta", "gamma"],
            "stress_breaking": False,
        })

    def test_export_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaCivilizationSimulationReporter(output_dir=tmpdir)
            filepath = reporter.export_json(self.report)
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = json.load(f)
            assert content["report_id"] == self.report.report_id
            assert "overall_simulation_score" in content

    def test_export_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaCivilizationSimulationReporter(output_dir=tmpdir)
            filepath = reporter.export_markdown(self.report)
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "# MetaCivilization Simulation Report" in content
            assert self.report.report_id in content

    def test_export_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaCivilizationSimulationReporter(output_dir=tmpdir)
            filepath = reporter.export_html(self.report)
            assert os.path.isfile(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert self.report.report_id in content
            assert "<title>MetaCivilization Simulation Report</title>" in content
