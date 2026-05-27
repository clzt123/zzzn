from __future__ import annotations

import json
import os
import tempfile
import threading
import uuid
from datetime import datetime

import pytest

from learning.continuous_adaptation.adaptation_controller import BoundedAdaptationController
from learning.continuous_adaptation.correction_ingestor import OperatorCorrectionIngestor
from learning.continuous_adaptation.engine import (
    ContinuousAdaptationEngine,
    PREFIX,
)
from learning.continuous_adaptation.learning_governor import OnlineLearningGovernor
from learning.continuous_adaptation.policy_feedback_optimizer import PolicyFeedbackOptimizer
from learning.continuous_adaptation.prompt_evolver import AdaptivePromptEvolver
from learning.continuous_adaptation.rca_reinforcer import RCAOutcomeReinforcer
from learning.continuous_adaptation.reporter import ContinuousAdaptationReporter
from learning.continuous_adaptation.schemas import (
    AdaptivePromptEvolution,
    BoundedAutonomousAdaptation,
    ContinuousAdaptationReport,
    OnlineLearningGovernance,
    OperatorCorrectionIngestion,
    PolicyFeedbackOptimization,
    RCAOutcomeReinforcement,
    StrategyConvergenceLearning,
)
from learning.continuous_adaptation.strategy_converger import StrategyConvergenceLearner


# ---------------------------------------------------------------------------
# Schema default tests (8)
# ---------------------------------------------------------------------------

class TestSchemaDefaults:
    def test_governance_defaults(self) -> None:
        obj = OnlineLearningGovernance(learning_id="gov-1", learning_rate=0.5, adaptation_approvals=0)
        assert obj.bounded_adaptation is False
        assert obj.policy_bounds == []
        assert obj.__version__ == "1.0.0"

    def test_prompt_evolution_defaults(self) -> None:
        obj = AdaptivePromptEvolution(evolution_id="evo-1", evolution_fitness=0.7)
        assert obj.prompt_versions == []
        assert obj.prompt_hash_chain == ""
        assert obj.stability_preserved is True

    def test_rca_reinforcement_defaults(self) -> None:
        obj = RCAOutcomeReinforcement(reinforcement_id="rca-1", reinforcement_score=0.6, learning_retention=0.8)
        assert obj.rca_patterns == []
        assert obj.outcome_verified is False

    def test_policy_feedback_defaults(self) -> None:
        obj = PolicyFeedbackOptimization(optimization_id="opt-1", feedback_cycles=3, optimization_gain=0.4)
        assert obj.policy_drift_detected is False
        assert obj.feedback_hash == ""

    def test_correction_ingestion_defaults(self) -> None:
        obj = OperatorCorrectionIngestion(correction_id="corr-1", corrections_ingested=5, correction_acceptance_rate=0.8)
        assert obj.labeled_corrections == []
        assert obj.correction_lineage_hash == ""

    def test_strategy_convergence_defaults(self) -> None:
        obj = StrategyConvergenceLearning(convergence_id="conv-1", strategy_iterations=10, convergence_score=0.65, convergence_stability=0.7)
        assert obj.strategies_evaluated == []

    def test_bounded_adaptation_defaults(self) -> None:
        obj = BoundedAutonomousAdaptation(adaptation_id="adapt-1", adaptation_safety_score=0.75, override_triggers=0)
        assert obj.autonomy_bounds == []
        assert obj.is_bounded is True
        assert obj.rollback_count == 0

    def test_report_defaults(self) -> None:
        obj = ContinuousAdaptationReport(report_id="RPT-1", generated_at=datetime.utcnow())
        assert obj.online_learning_governance is None
        assert obj.adaptive_prompt_evolution is None
        assert obj.rca_outcome_reinforcement is None
        assert obj.policy_feedback_optimization is None
        assert obj.operator_correction_ingestion is None
        assert obj.strategy_convergence_learning is None
        assert obj.bounded_autonomous_adaptation is None
        assert obj.overall_adaptation_score == 0.0
        assert obj.summary == ""


# ---------------------------------------------------------------------------
# Schema custom values tests (8)
# ---------------------------------------------------------------------------

class TestSchemaCustomValues:
    def test_governance_custom(self) -> None:
        obj = OnlineLearningGovernance(
            learning_id="gov-custom",
            policy_bounds=["low", "high"],
            learning_rate=0.3,
            adaptation_approvals=5,
            bounded_adaptation=True,
        )
        assert obj.policy_bounds == ["low", "high"]
        assert obj.learning_rate == 0.3
        assert obj.adaptation_approvals == 5
        assert obj.bounded_adaptation is True
        assert obj.__version__ == "1.0.0"

    def test_prompt_evolution_custom(self) -> None:
        obj = AdaptivePromptEvolution(
            evolution_id="evo-custom",
            prompt_versions=["v1", "v2"],
            evolution_fitness=0.9,
            prompt_hash_chain="abc123",
            stability_preserved=False,
        )
        assert obj.prompt_versions == ["v1", "v2"]
        assert obj.evolution_fitness == 0.9
        assert obj.prompt_hash_chain == "abc123"
        assert obj.stability_preserved is False

    def test_rca_reinforcement_custom(self) -> None:
        obj = RCAOutcomeReinforcement(
            reinforcement_id="rca-custom",
            rca_patterns=["p1", "p2"],
            reinforcement_score=0.8,
            outcome_verified=True,
            learning_retention=0.9,
        )
        assert obj.rca_patterns == ["p1", "p2"]
        assert obj.reinforcement_score == 0.8
        assert obj.outcome_verified is True

    def test_policy_feedback_custom(self) -> None:
        obj = PolicyFeedbackOptimization(
            optimization_id="opt-custom",
            feedback_cycles=7,
            optimization_gain=0.6,
            policy_drift_detected=True,
            feedback_hash="hash456",
        )
        assert obj.feedback_cycles == 7
        assert obj.optimization_gain == 0.6
        assert obj.policy_drift_detected is True
        assert obj.feedback_hash == "hash456"

    def test_correction_ingestion_custom(self) -> None:
        obj = OperatorCorrectionIngestion(
            correction_id="corr-custom",
            corrections_ingested=12,
            correction_acceptance_rate=0.9,
            labeled_corrections=["l1", "l2"],
            correction_lineage_hash="lineage789",
        )
        assert obj.corrections_ingested == 12
        assert obj.correction_acceptance_rate == 0.9
        assert obj.labeled_corrections == ["l1", "l2"]
        assert obj.correction_lineage_hash == "lineage789"

    def test_strategy_convergence_custom(self) -> None:
        obj = StrategyConvergenceLearning(
            convergence_id="conv-custom",
            strategy_iterations=20,
            convergence_score=0.85,
            convergence_stability=0.9,
            strategies_evaluated=["A", "B"],
        )
        assert obj.strategy_iterations == 20
        assert obj.convergence_score == 0.85
        assert obj.convergence_stability == 0.9
        assert obj.strategies_evaluated == ["A", "B"]

    def test_bounded_adaptation_custom(self) -> None:
        obj = BoundedAutonomousAdaptation(
            adaptation_id="adapt-custom",
            autonomy_bounds=["safety"],
            adaptation_safety_score=0.5,
            override_triggers=3,
            is_bounded=False,
            rollback_count=2,
        )
        assert obj.autonomy_bounds == ["safety"]
        assert obj.adaptation_safety_score == 0.5
        assert obj.override_triggers == 3
        assert obj.is_bounded is False
        assert obj.rollback_count == 2

    def test_report_custom(self) -> None:
        gov = OnlineLearningGovernance(learning_id="g", learning_rate=0.5, adaptation_approvals=0)
        obj = ContinuousAdaptationReport(
            report_id="RPT-CUSTOM",
            generated_at=datetime.utcnow(),
            online_learning_governance=gov,
            overall_adaptation_score=0.75,
            summary="Custom summary",
        )
        assert obj.online_learning_governance is not None
        assert obj.overall_adaptation_score == 0.75
        assert obj.summary == "Custom summary"


# ---------------------------------------------------------------------------
# Component tests (21)
# ---------------------------------------------------------------------------

class TestLearningGovernor:
    def test_run_defaults(self) -> None:
        gov = OnlineLearningGovernor()
        result = gov.run()
        assert "learning_id" in result
        assert result["policy_bounds"] == ["min_confidence", "max_deviation", "stability_threshold"]
        assert result["learning_rate"] == 0.5
        assert result["bounded_adaptation"] is False

    def test_run_custom_data(self) -> None:
        gov = OnlineLearningGovernor()
        result = gov.run({
            "learning_id": "custom-id",
            "policy_bounds": ["custom_bounds"],
            "learning_rate": 0.3,
            "bounded_adaptation": True,
        })
        assert result["learning_id"] == "custom-id"
        assert result["policy_bounds"] == ["custom_bounds"]
        assert result["learning_rate"] == 0.3
        assert result["bounded_adaptation"] is True

    def test_to_schema(self) -> None:
        gov = OnlineLearningGovernor()
        result = gov.run()
        schema = gov.to_schema(result)
        assert isinstance(schema, OnlineLearningGovernance)
        assert schema.learning_id == result["learning_id"]


class TestAdaptivePromptEvolver:
    def test_run_defaults(self) -> None:
        evolver = AdaptivePromptEvolver()
        result = evolver.run()
        assert "evolution_id" in result
        assert result["prompt_versions"] == ["v1.0", "v1.1", "v2.0"]
        assert result["evolution_fitness"] == 0.7
        assert result["stability_preserved"] is True
        assert len(result["prompt_hash_chain"]) > 0

    def test_run_custom_data(self) -> None:
        evolver = AdaptivePromptEvolver()
        result = evolver.run({
            "evolution_id": "evo-custom",
            "prompt_versions": ["x1", "x2"],
            "evolution_fitness": 0.9,
        })
        assert result["evolution_id"] == "evo-custom"
        assert result["prompt_versions"] == ["x1", "x2"]

    def test_to_schema(self) -> None:
        evolver = AdaptivePromptEvolver()
        result = evolver.run()
        schema = evolver.to_schema(result)
        assert isinstance(schema, AdaptivePromptEvolution)


class TestRCAOutcomeReinforcer:
    def test_run_defaults(self) -> None:
        reinforcer = RCAOutcomeReinforcer()
        result = reinforcer.run()
        assert "reinforcement_id" in result
        assert result["rca_patterns"] == ["5-whys", "fishbone", "fault-tree"]
        assert result["reinforcement_score"] == 0.6
        assert result["outcome_verified"] is False

    def test_run_custom_data(self) -> None:
        reinforcer = RCAOutcomeReinforcer()
        result = reinforcer.run({
            "reinforcement_id": "rca-custom",
            "rca_patterns": ["p1"],
            "reinforcement_score": 0.8,
            "outcome_verified": True,
        })
        assert result["reinforcement_id"] == "rca-custom"
        assert result["rca_patterns"] == ["p1"]
        assert result["reinforcement_score"] == 0.8
        assert result["outcome_verified"] is True

    def test_to_schema(self) -> None:
        reinforcer = RCAOutcomeReinforcer()
        result = reinforcer.run()
        schema = reinforcer.to_schema(result)
        assert isinstance(schema, RCAOutcomeReinforcement)


class TestPolicyFeedbackOptimizer:
    def test_run_defaults(self) -> None:
        optimizer = PolicyFeedbackOptimizer()
        result = optimizer.run()
        assert "optimization_id" in result
        assert result["feedback_cycles"] == 3
        assert result["optimization_gain"] == 0.4
        assert result["policy_drift_detected"] is False
        assert len(result["feedback_hash"]) > 0

    def test_run_custom_data(self) -> None:
        optimizer = PolicyFeedbackOptimizer()
        result = optimizer.run({
            "optimization_id": "opt-custom",
            "feedback_cycles": 10,
            "optimization_gain": 0.7,
            "policy_drift_detected": True,
        })
        assert result["optimization_id"] == "opt-custom"
        assert result["feedback_cycles"] == 10
        assert result["policy_drift_detected"] is True

    def test_to_schema(self) -> None:
        optimizer = PolicyFeedbackOptimizer()
        result = optimizer.run()
        schema = optimizer.to_schema(result)
        assert isinstance(schema, PolicyFeedbackOptimization)


class TestOperatorCorrectionIngestor:
    def test_run_defaults(self) -> None:
        ingestor = OperatorCorrectionIngestor()
        result = ingestor.run()
        assert "correction_id" in result
        assert result["corrections_ingested"] == 5
        assert result["correction_acceptance_rate"] == 0.8
        assert result["labeled_corrections"] == ["fix-001", "fix-002", "fix-003"]
        assert len(result["correction_lineage_hash"]) > 0

    def test_run_custom_data(self) -> None:
        ingestor = OperatorCorrectionIngestor()
        result = ingestor.run({
            "correction_id": "corr-custom",
            "corrections_ingested": 10,
            "correction_acceptance_rate": 0.95,
            "labeled_corrections": ["l1"],
        })
        assert result["correction_id"] == "corr-custom"
        assert result["corrections_ingested"] == 10
        assert result["labeled_corrections"] == ["l1"]

    def test_to_schema(self) -> None:
        ingestor = OperatorCorrectionIngestor()
        result = ingestor.run()
        schema = ingestor.to_schema(result)
        assert isinstance(schema, OperatorCorrectionIngestion)


class TestStrategyConvergenceLearner:
    def test_run_defaults(self) -> None:
        learner = StrategyConvergenceLearner()
        result = learner.run()
        assert "convergence_id" in result
        assert result["strategy_iterations"] == 10
        assert result["convergence_score"] == 0.65
        assert result["strategies_evaluated"] == ["strategy-A", "strategy-B", "strategy-C"]

    def test_run_custom_data(self) -> None:
        learner = StrategyConvergenceLearner()
        result = learner.run({
            "convergence_id": "conv-custom",
            "strategy_iterations": 5,
            "convergence_score": 0.9,
            "strategies_evaluated": ["s1", "s2"],
        })
        assert result["convergence_id"] == "conv-custom"
        assert result["strategy_iterations"] == 5

    def test_to_schema(self) -> None:
        learner = StrategyConvergenceLearner()
        result = learner.run()
        schema = learner.to_schema(result)
        assert isinstance(schema, StrategyConvergenceLearning)


class TestBoundedAdaptationController:
    def test_run_defaults(self) -> None:
        controller = BoundedAdaptationController()
        result = controller.run()
        assert "adaptation_id" in result
        assert result["autonomy_bounds"] == ["safety", "performance", "compliance"]
        assert result["adaptation_safety_score"] == 0.75
        assert result["is_bounded"] is True
        assert result["rollback_count"] == 0

    def test_run_custom_data(self) -> None:
        controller = BoundedAdaptationController()
        result = controller.run({
            "adaptation_id": "adapt-custom",
            "autonomy_bounds": ["bounds-custom"],
            "adaptation_safety_score": 0.5,
            "rollback_count": 5,
        })
        assert result["adaptation_id"] == "adapt-custom"
        assert result["adaptation_safety_score"] == 0.5
        assert result["rollback_count"] == 5

    def test_to_schema(self) -> None:
        controller = BoundedAdaptationController()
        result = controller.run()
        schema = controller.to_schema(result)
        assert isinstance(schema, BoundedAutonomousAdaptation)


# ---------------------------------------------------------------------------
# Engine tests (8)
# ---------------------------------------------------------------------------

class TestEngine:
    def setup_method(self) -> None:
        ContinuousAdaptationEngine.reset_instance()

    def teardown_method(self) -> None:
        ContinuousAdaptationEngine.reset_instance()

    def test_singleton(self) -> None:
        e1 = ContinuousAdaptationEngine.get_instance()
        e2 = ContinuousAdaptationEngine.get_instance()
        assert e1 is e2

    def test_reset(self) -> None:
        e1 = ContinuousAdaptationEngine.get_instance()
        ContinuousAdaptationEngine.reset_instance()
        e2 = ContinuousAdaptationEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self) -> None:
        instances: list[ContinuousAdaptationEngine] = []

        def get() -> None:
            instances.append(ContinuousAdaptationEngine.get_instance())

        threads = [threading.Thread(target=get) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_empty_data(self) -> None:
        engine = ContinuousAdaptationEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, ContinuousAdaptationReport)
        assert report.report_id.startswith(PREFIX)
        assert report.overall_adaptation_score >= 0.0
        assert report.online_learning_governance is not None
        assert report.adaptive_prompt_evolution is not None
        assert report.rca_outcome_reinforcement is not None
        assert report.policy_feedback_optimization is not None
        assert report.operator_correction_ingestion is not None
        assert report.strategy_convergence_learning is not None
        assert report.bounded_autonomous_adaptation is not None

    def test_full_data(self) -> None:
        engine = ContinuousAdaptationEngine.get_instance()
        report = engine.assess({"learning_rate": 0.1, "reinforcement_score": 0.9})
        assert report.online_learning_governance is not None
        assert report.online_learning_governance.learning_rate == 0.1
        assert report.rca_outcome_reinforcement is not None
        assert report.rca_outcome_reinforcement.reinforcement_score == 0.9

    def test_report_id_format(self) -> None:
        engine = ContinuousAdaptationEngine.get_instance()
        report = engine.assess()
        assert report.report_id.startswith("LCA-")
        parts = report.report_id.split("-")
        assert len(parts) == 4  # LCA, date, time, 8hex
        assert len(parts[3]) == 8

    def test_report_id_uniqueness(self) -> None:
        engine = ContinuousAdaptationEngine.get_instance()
        ids = set()
        for _ in range(20):
            report = engine.assess()
            ids.add(report.report_id)
        assert len(ids) == 20

    def test_determinism(self) -> None:
        ContinuousAdaptationEngine.reset_instance()
        e1 = ContinuousAdaptationEngine.get_instance()
        report1 = e1.assess({"learning_rate": 0.5, "reinforcement_score": 0.6,
                             "optimization_gain": 0.4, "convergence_score": 0.65,
                             "adaptation_safety_score": 0.75})

        ContinuousAdaptationEngine.reset_instance()
        e2 = ContinuousAdaptationEngine.get_instance()
        report2 = e2.assess({"learning_rate": 0.5, "reinforcement_score": 0.6,
                             "optimization_gain": 0.4, "convergence_score": 0.65,
                             "adaptation_safety_score": 0.75})

        assert report1.overall_adaptation_score == report2.overall_adaptation_score


# ---------------------------------------------------------------------------
# Reporter tests (3)
# ---------------------------------------------------------------------------

class TestReporter:
    def test_export_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuousAdaptationReporter(tmpdir)
            engine = ContinuousAdaptationEngine.get_instance()
            report = engine.assess()
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == report.report_id
            assert "generated_at" in data
            assert "overall_adaptation_score" in data

    def test_export_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuousAdaptationReporter(tmpdir)
            engine = ContinuousAdaptationEngine.get_instance()
            report = engine.assess()
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "ContinuousAdaptation Simulation Report" in content
            assert report.report_id in content

    def test_export_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuousAdaptationReporter(tmpdir)
            engine = ContinuousAdaptationEngine.get_instance()
            report = engine.assess()
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "ContinuousAdaptation Simulation Report" in content
            assert "<table>" in content


# ---------------------------------------------------------------------------
# Additional tests
# ---------------------------------------------------------------------------

def test_prefix() -> None:
    assert PREFIX == "LCA"


def test_list_field_isolation() -> None:
    data = {"policy_bounds": ["b1", "b2"]}
    gov = OnlineLearningGovernor()
    result1 = gov.run(data)
    data["policy_bounds"].append("b3")
    result2 = gov.run(data)
    assert "b3" in result2["policy_bounds"]
    # List from default run should be isolated
    result3 = gov.run()
    assert result3["policy_bounds"] == ["min_confidence", "max_deviation", "stability_threshold"]


def test_adaptation_controller_rollback_count() -> None:
    controller = BoundedAdaptationController()
    result = controller.run({"rollback_count": 3})
    assert result["rollback_count"] == 3

    schema = controller.to_schema(result)
    assert schema.rollback_count == 3


def test_bounded_adaptation_prevents_unbounded() -> None:
    controller = BoundedAdaptationController()
    result_default = controller.run()
    assert result_default["is_bounded"] is True

    result_unbounded = controller.run({"is_bounded": False})
    assert result_unbounded["is_bounded"] is False

    # Default should still be bounded
    result2 = controller.run()
    assert result2["is_bounded"] is True


def test_learning_is_bounded_and_replayable() -> None:
    gov = OnlineLearningGovernor()
    result1 = gov.run({"learning_rate": 0.4, "bounded_adaptation": True})
    assert result1["bounded_adaptation"] is True
    assert result1["learning_rate"] == 0.4

    # Replay with same params produces same values
    result2 = gov.run({"learning_rate": 0.4, "bounded_adaptation": True})
    assert result2["bounded_adaptation"] is True
    assert result2["learning_rate"] == 0.4


def test_corrections_have_lineage_hash() -> None:
    ingestor = OperatorCorrectionIngestor()
    result = ingestor.run({"labeled_corrections": ["a", "b", "c"]})
    assert "correction_lineage_hash" in result
    assert len(result["correction_lineage_hash"]) > 0
    assert isinstance(result["correction_lineage_hash"], str)
    assert len(result["correction_lineage_hash"]) == 64  # sha256 hex digest is 64 chars
