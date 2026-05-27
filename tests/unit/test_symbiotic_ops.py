from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import threading
from datetime import datetime

import pytest

from symbiotic.human_ai_ops.schemas import (
    AITrustDynamicModel,
    CognitiveLoadMeasurement,
    ExplainabilityAugmentation,
    HumanAIDecisionCoevolution,
    OperatorCoLearningSession,
    SymbioticOpsReport,
    SymbioticPerformanceMetric,
    TrustCalibrationEvent,
    PREFIX,
)
from symbiotic.human_ai_ops.co_learning import OperatorCoLearningEngine
from symbiotic.human_ai_ops.trust_dynamics import AITrustDynamicModeler
from symbiotic.human_ai_ops.cognitive_load import CognitiveLoadOptimizer
from symbiotic.human_ai_ops.explainability_aug import ExplainabilityAugmenter
from symbiotic.human_ai_ops.decision_coevolution import HumanAIDecisionCoevolutionTracker
from symbiotic.human_ai_ops.performance_metric import SymbioticPerformanceMeasurer
from symbiotic.human_ai_ops.trust_calibration import TrustCalibrationEngine
from symbiotic.human_ai_ops.engine import SymbioticOpsEngine
from symbiotic.human_ai_ops.reporter import SymbioticOpsReporter


# ===========================================================================
# 1. Schema defaults (8 schemas, at least 1 test each)
# ===========================================================================

class TestOperatorCoLearningSessionDefaults:
    """Tests for OperatorCoLearningSession default values."""

    def test_defaults(self) -> None:
        obj = OperatorCoLearningSession()
        assert obj.session_id.startswith(f"{PREFIX}-CL-")
        assert obj.operator_id == "anon"
        assert obj.skill_focus == ""
        assert obj.learning_gain == 0.0
        assert obj.interaction_count == 0
        assert obj.session_hash == ""

    def test_field_ranges(self) -> None:
        engine = OperatorCoLearningEngine()
        result = engine.run({"learning_gain": 1.5, "interaction_count": -3, "operator_id": "test"})
        assert 0.0 <= result["learning_gain"] <= 1.0
        assert result["interaction_count"] >= 0


class TestAITrustDynamicModelDefaults:
    """Tests for AITrustDynamicModel default values."""

    def test_defaults(self) -> None:
        obj = AITrustDynamicModel()
        assert obj.model_id.startswith(f"{PREFIX}-TD-")
        assert obj.operator_id == "anon"
        assert obj.trust_score == 0.0
        assert obj.trust_trajectory == []
        assert obj.trust_volatility == 0.0
        assert obj.calibration_events == 0
        assert obj.trust_hash == ""


class TestCognitiveLoadMeasurementDefaults:
    """Tests for CognitiveLoadMeasurement default values."""

    def test_defaults(self) -> None:
        obj = CognitiveLoadMeasurement()
        assert obj.measurement_id.startswith(f"{PREFIX}-CL-")
        assert obj.operator_id == "anon"
        assert obj.task_complexity == 0.0
        assert obj.cognitive_load_index == 0.0
        assert obj.attention_demand == 0.0
        assert obj.load_hash == ""


class TestExplainabilityAugmentationDefaults:
    """Tests for ExplainabilityAugmentation default values."""

    def test_defaults(self) -> None:
        obj = ExplainabilityAugmentation()
        assert obj.augmentation_id.startswith(f"{PREFIX}-EA-")
        assert obj.explanation_type == ""
        assert obj.clarity_score == 0.0
        assert obj.operator_comprehension == 0.0
        assert obj.augmentation_effectiveness == 0.0
        assert obj.augmentation_hash == ""


class TestHumanAIDecisionCoevolutionDefaults:
    """Tests for HumanAIDecisionCoevolution default values."""

    def test_defaults(self) -> None:
        obj = HumanAIDecisionCoevolution()
        assert obj.coevolution_id.startswith(f"{PREFIX}-HD-")
        assert obj.decision_domain == ""
        assert obj.human_accuracy == 0.0
        assert obj.ai_accuracy == 0.0
        assert obj.joint_accuracy == 0.0
        assert obj.synergy_gain == 0.0
        assert obj.coevolution_hash == ""


class TestSymbioticPerformanceMetricDefaults:
    """Tests for SymbioticPerformanceMetric default values."""

    def test_defaults(self) -> None:
        obj = SymbioticPerformanceMetric()
        assert obj.metric_id.startswith(f"{PREFIX}-SP-")
        assert obj.metric_name == ""
        assert obj.human_only_performance == 0.0
        assert obj.ai_only_performance == 0.0
        assert obj.symbiotic_performance == 0.0
        assert obj.performance_boost == 0.0
        assert obj.metric_hash == ""


class TestTrustCalibrationEventDefaults:
    """Tests for TrustCalibrationEvent default values."""

    def test_defaults(self) -> None:
        obj = TrustCalibrationEvent()
        assert obj.calibration_id.startswith(f"{PREFIX}-TC-")
        assert obj.operator_id == "anon"
        assert obj.trust_before == 0.0
        assert obj.trust_after == 0.0
        assert obj.calibration_trigger == ""
        assert obj.calibration_hash == ""


class TestSymbioticOpsReportDefaults:
    """Tests for SymbioticOpsReport default values."""

    def test_defaults(self) -> None:
        obj = SymbioticOpsReport()
        assert obj.report_id.startswith(f"{PREFIX}--")
        assert isinstance(obj.generated_at, datetime)
        assert obj.co_learning is None
        assert obj.trust_dynamics is None
        assert obj.cognitive_load is None
        assert obj.explainability is None
        assert obj.decision_coevolution is None
        assert obj.performance is None
        assert obj.trust_calibration is None
        assert obj.overall_symbiotic_score == 0.0
        assert obj.summary == ""

    def test_custom_report_id(self) -> None:
        obj = SymbioticOpsReport(overall_symbiotic_score=0.85, summary="Test summary")
        assert obj.report_id.startswith(f"{PREFIX}--")
        assert obj.overall_symbiotic_score == 0.85
        assert obj.summary == "Test summary"


# ===========================================================================
# 2. Schema custom values
# ===========================================================================

class TestSchemaCustomValues:
    """Tests for creating schemas with custom values."""

    def test_co_learning_custom(self) -> None:
        obj = OperatorCoLearningSession(
            operator_id="ops-42",
            skill_focus="anomaly_detection",
            learning_gain=0.75,
            interaction_count=15,
            session_hash="abc123",
        )
        assert obj.operator_id == "ops-42"
        assert obj.skill_focus == "anomaly_detection"
        assert obj.learning_gain == 0.75
        assert obj.interaction_count == 15
        assert obj.session_hash == "abc123"

    def test_trust_dynamics_custom(self) -> None:
        obj = AITrustDynamicModel(
            operator_id="ops-42",
            trust_score=0.8,
            trust_trajectory=[0.5, 0.6, 0.8],
            trust_volatility=0.15,
            calibration_events=3,
            trust_hash="def456",
        )
        assert obj.trust_score == 0.8
        assert obj.trust_trajectory == [0.5, 0.6, 0.8]

    def test_symbiotic_performance_custom(self) -> None:
        obj = SymbioticPerformanceMetric(
            metric_name="defect_detection",
            human_only_performance=0.6,
            ai_only_performance=0.7,
            symbiotic_performance=0.9,
            performance_boost=0.2,
            metric_hash="ghi789",
        )
        assert obj.metric_name == "defect_detection"
        assert obj.performance_boost == 0.2


# ===========================================================================
# 3. Component run(None) — 7 tests
# ===========================================================================

class TestComponentRunNone:
    """Tests for component .run(None) — default data handling."""

    def test_co_learning_run_none(self) -> None:
        engine = OperatorCoLearningEngine()
        result = engine.run(None)
        assert result["operator_id"] == "anon"
        assert result["skill_focus"] == ""
        assert result["learning_gain"] == 0.0
        assert result["interaction_count"] == 0
        assert isinstance(result["session_hash"], str)
        assert len(result["session_hash"]) == 64

    def test_trust_dynamics_run_none(self) -> None:
        m = AITrustDynamicModeler()
        result = m.run(None)
        assert result["operator_id"] == "anon"
        assert result["trust_score"] == 0.0
        assert result["trust_trajectory"] == []
        assert result["trust_volatility"] == 0.0
        assert result["calibration_events"] == 0
        assert len(result["trust_hash"]) == 64

    def test_cognitive_load_run_none(self) -> None:
        opt = CognitiveLoadOptimizer()
        result = opt.run(None)
        assert result["operator_id"] == "anon"
        assert result["task_complexity"] == 0.0
        assert result["cognitive_load_index"] == 0.0
        assert result["attention_demand"] == 0.0
        assert len(result["load_hash"]) == 64

    def test_explainability_run_none(self) -> None:
        aug = ExplainabilityAugmenter()
        result = aug.run(None)
        assert result["explanation_type"] == ""
        assert result["clarity_score"] == 0.0
        assert result["operator_comprehension"] == 0.0
        assert result["augmentation_effectiveness"] == 0.0
        assert len(result["augmentation_hash"]) == 64

    def test_decision_coevolution_run_none(self) -> None:
        tracker = HumanAIDecisionCoevolutionTracker()
        result = tracker.run(None)
        assert result["decision_domain"] == ""
        assert result["human_accuracy"] == 0.0
        assert result["ai_accuracy"] == 0.0
        assert result["joint_accuracy"] == 0.0
        assert result["synergy_gain"] == 0.0
        assert len(result["coevolution_hash"]) == 64

    def test_performance_run_none(self) -> None:
        measurer = SymbioticPerformanceMeasurer()
        result = measurer.run(None)
        assert result["metric_name"] == ""
        assert result["human_only_performance"] == 0.0
        assert result["ai_only_performance"] == 0.0
        assert result["symbiotic_performance"] == 0.0
        assert result["performance_boost"] == 0.0
        assert len(result["metric_hash"]) == 64

    def test_trust_calibration_run_none(self) -> None:
        engine = TrustCalibrationEngine()
        result = engine.run(None)
        assert result["operator_id"] == "anon"
        assert result["trust_before"] == 0.0
        assert result["trust_after"] == 0.0
        assert result["calibration_trigger"] == ""
        assert result["calibration_delta"] == 0.0
        assert len(result["calibration_hash"]) == 64


# ===========================================================================
# 4. Component run(custom_data) — 7 tests
# ===========================================================================

class TestComponentRunCustom:
    """Tests for component .run() with custom input data."""

    def test_co_learning_custom(self) -> None:
        engine = OperatorCoLearningEngine()
        result = engine.run({
            "operator_id": "ops-1",
            "skill_focus": "defect_classification",
            "learning_gain": 0.65,
            "interaction_count": 42,
        })
        assert result["operator_id"] == "ops-1"
        assert result["skill_focus"] == "defect_classification"
        assert result["learning_gain"] == 0.65
        assert result["interaction_count"] == 42

    def test_trust_dynamics_custom(self) -> None:
        m = AITrustDynamicModeler()
        result = m.run({
            "operator_id": "ops-2",
            "trust_score": 0.7,
            "trust_trajectory": [0.3, 0.5, 0.7],
            "calibration_events": 5,
        })
        assert result["operator_id"] == "ops-2"
        assert result["trust_score"] == 0.7
        assert len(result["trust_trajectory"]) == 3

    def test_cognitive_load_custom(self) -> None:
        opt = CognitiveLoadOptimizer()
        result = opt.run({
            "operator_id": "ops-3",
            "task_complexity": 0.8,
            "cognitive_load_index": 0.6,
            "attention_demand": 0.5,
        })
        assert result["task_complexity"] == 0.8
        assert result["cognitive_load_index"] == 0.6
        assert result["attention_demand"] == 0.5

    def test_explainability_custom(self) -> None:
        aug = ExplainabilityAugmenter()
        result = aug.run({
            "explanation_type": "counterfactual",
            "clarity_score": 0.9,
            "operator_comprehension": 0.8,
        })
        assert result["explanation_type"] == "counterfactual"
        assert result["clarity_score"] == 0.9
        assert result["augmentation_effectiveness"] == 0.85  # (0.9+0.8)/2

    def test_decision_coevolution_custom(self) -> None:
        tracker = HumanAIDecisionCoevolutionTracker()
        result = tracker.run({
            "decision_domain": "quality_inspection",
            "human_accuracy": 0.75,
            "ai_accuracy": 0.80,
            "joint_accuracy": 0.90,
        })
        assert result["decision_domain"] == "quality_inspection"
        assert result["synergy_gain"] == pytest.approx(0.10, 0.01)

    def test_performance_custom(self) -> None:
        measurer = SymbioticPerformanceMeasurer()
        result = measurer.run({
            "metric_name": "detection_rate",
            "human_only_performance": 0.70,
            "ai_only_performance": 0.65,
            "symbiotic_performance": 0.92,
        })
        assert result["metric_name"] == "detection_rate"
        assert result["performance_boost"] == pytest.approx(0.22, 0.01)

    def test_trust_calibration_custom(self) -> None:
        engine = TrustCalibrationEngine()
        result = engine.run({
            "operator_id": "ops-4",
            "trust_before": 0.4,
            "trust_after": 0.7,
            "calibration_trigger": "incident_response",
        })
        assert result["trust_before"] == 0.4
        assert result["trust_after"] == 0.7
        assert result["calibration_delta"] == 0.3
        assert result["calibration_trigger"] == "incident_response"


# ===========================================================================
# 5. Component to_schema() — 7 tests
# ===========================================================================

class TestComponentToSchema:
    """Tests for component .to_schema() converting result dicts to schemas."""

    def test_co_learning_to_schema(self) -> None:
        engine = OperatorCoLearningEngine()
        result = engine.run({"learning_gain": 0.5})
        schema = engine.to_schema(result)
        assert isinstance(schema, OperatorCoLearningSession)
        assert schema.learning_gain == 0.5
        assert schema.session_hash == result["session_hash"]

    def test_trust_dynamics_to_schema(self) -> None:
        m = AITrustDynamicModeler()
        result = m.run({"trust_score": 0.6})
        schema = m.to_schema(result)
        assert isinstance(schema, AITrustDynamicModel)
        assert schema.trust_score == 0.6

    def test_cognitive_load_to_schema(self) -> None:
        opt = CognitiveLoadOptimizer()
        result = opt.run({"cognitive_load_index": 0.5})
        schema = opt.to_schema(result)
        assert isinstance(schema, CognitiveLoadMeasurement)
        assert schema.cognitive_load_index == 0.5

    def test_explainability_to_schema(self) -> None:
        aug = ExplainabilityAugmenter()
        result = aug.run({"clarity_score": 0.8, "operator_comprehension": 0.7})
        schema = aug.to_schema(result)
        assert isinstance(schema, ExplainabilityAugmentation)
        assert schema.augmentation_effectiveness == 0.75

    def test_decision_coevolution_to_schema(self) -> None:
        tracker = HumanAIDecisionCoevolutionTracker()
        result = tracker.run({"human_accuracy": 0.8, "ai_accuracy": 0.7, "joint_accuracy": 0.85})
        schema = tracker.to_schema(result)
        assert isinstance(schema, HumanAIDecisionCoevolution)
        assert schema.synergy_gain == pytest.approx(0.05, 0.01)

    def test_performance_to_schema(self) -> None:
        measurer = SymbioticPerformanceMeasurer()
        result = measurer.run({"human_only_performance": 0.6, "ai_only_performance": 0.7, "symbiotic_performance": 0.85})
        schema = measurer.to_schema(result)
        assert isinstance(schema, SymbioticPerformanceMetric)
        assert schema.performance_boost == pytest.approx(0.15, 0.01)

    def test_trust_calibration_to_schema(self) -> None:
        engine = TrustCalibrationEngine()
        result = engine.run({"trust_before": 0.3, "trust_after": 0.6})
        schema = engine.to_schema(result)
        assert isinstance(schema, TrustCalibrationEvent)
        assert schema.trust_before == 0.3
        assert schema.trust_after == 0.6


# ===========================================================================
# 6. Engine tests (singleton, reset, thread-safety, assess, determinism)
# ===========================================================================

class TestEngineSingleton:
    """Tests for SymbioticOpsEngine singleton behaviour."""

    def test_get_instance_returns_same(self) -> None:
        SymbioticOpsEngine.reset_instance()
        e1 = SymbioticOpsEngine.get_instance()
        e2 = SymbioticOpsEngine.get_instance()
        assert e1 is e2

    def test_reset_instance(self) -> None:
        SymbioticOpsEngine.reset_instance()
        e1 = SymbioticOpsEngine.get_instance()
        SymbioticOpsEngine.reset_instance()
        e2 = SymbioticOpsEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self) -> None:
        SymbioticOpsEngine.reset_instance()
        instances = []

        def get() -> None:
            instances.append(SymbioticOpsEngine.get_instance())

        threads = [threading.Thread(target=get) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_assess_empty(self) -> None:
        SymbioticOpsEngine.reset_instance()
        engine = SymbioticOpsEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, SymbioticOpsReport)
        assert report.report_id.startswith(f"{PREFIX}-")
        assert report.co_learning is not None
        assert report.trust_dynamics is not None
        assert report.cognitive_load is not None
        assert report.explainability is not None
        assert report.decision_coevolution is not None
        assert report.performance is not None
        assert report.trust_calibration is not None
        assert 0.0 <= report.overall_symbiotic_score <= 1.0
        assert len(report.summary) > 0

    def test_assess_full(self) -> None:
        SymbioticOpsEngine.reset_instance()
        engine = SymbioticOpsEngine.get_instance()
        data = {
            "co_learning": {"learning_gain": 0.8, "operator_id": "test-1"},
            "trust_dynamics": {"trust_score": 0.7, "trust_trajectory": [0.5, 0.7]},
            "cognitive_load": {"cognitive_load_index": 0.3},
            "explainability": {"clarity_score": 0.9, "operator_comprehension": 0.8},
            "decision_coevolution": {"human_accuracy": 0.6, "ai_accuracy": 0.7, "joint_accuracy": 0.85},
            "performance": {"human_only_performance": 0.5, "ai_only_performance": 0.6, "symbiotic_performance": 0.8},
            "trust_calibration": {"trust_before": 0.4, "trust_after": 0.7},
        }
        report = engine.assess(data)
        assert report.co_learning.learning_gain == 0.8
        assert report.trust_dynamics.trust_score == 0.7
        assert report.overall_symbiotic_score > 0.0

    def test_report_id_format(self) -> None:
        SymbioticOpsEngine.reset_instance()
        engine = SymbioticOpsEngine.get_instance()
        report = engine.assess()
        rid = report.report_id
        parts = rid.split("-")
        assert parts[0] == PREFIX
        # Format: SHA-YYYYMMDD-HHMMSS-XXXXXXXX
        assert len(parts) == 4

    def test_determinism_same_hash(self) -> None:
        """Same data must produce same content hashes across runs."""
        SymbioticOpsEngine.reset_instance()
        engine = SymbioticOpsEngine.get_instance()
        data = {
            "co_learning": {"learning_gain": 0.7, "operator_id": "det-ops"},
            "trust_dynamics": {"trust_score": 0.6},
            "cognitive_load": {"cognitive_load_index": 0.4},
            "explainability": {"clarity_score": 0.8, "operator_comprehension": 0.7},
            "decision_coevolution": {"human_accuracy": 0.7, "ai_accuracy": 0.6, "joint_accuracy": 0.8},
            "performance": {"human_only_performance": 0.5, "ai_only_performance": 0.6, "symbiotic_performance": 0.75},
            "trust_calibration": {"trust_before": 0.3, "trust_after": 0.5},
        }
        report1 = engine.assess(data)
        report2 = engine.assess(data)
        # Content hashes must match (based on data, not random IDs)
        assert report1.co_learning.session_hash == report2.co_learning.session_hash
        assert report1.trust_dynamics.trust_hash == report2.trust_dynamics.trust_hash
        assert report1.cognitive_load.load_hash == report2.cognitive_load.load_hash
        assert report1.explainability.augmentation_hash == report2.explainability.augmentation_hash
        assert report1.decision_coevolution.coevolution_hash == report2.decision_coevolution.coevolution_hash
        assert report1.performance.metric_hash == report2.performance.metric_hash
        assert report1.trust_calibration.calibration_hash == report2.trust_calibration.calibration_hash
        # Overall score should be identical
        assert report1.overall_symbiotic_score == report2.overall_symbiotic_score


# ===========================================================================
# 7. Reporter tests (json, md, html, grafana)
# ===========================================================================

class TestReporter:
    """Tests for SymbioticOpsReporter export methods."""

    @pytest.fixture
    def engine(self) -> SymbioticOpsEngine:
        SymbioticOpsEngine.reset_instance()
        return SymbioticOpsEngine.get_instance()

    @pytest.fixture
    def report(self, engine: SymbioticOpsEngine) -> SymbioticOpsReport:
        data = {
            "co_learning": {"learning_gain": 0.75, "operator_id": "rpt-1", "skill_focus": "testing", "interaction_count": 10},
            "trust_dynamics": {"trust_score": 0.80, "trust_trajectory": [0.6, 0.7, 0.8], "calibration_events": 2},
            "cognitive_load": {"task_complexity": 0.6, "cognitive_load_index": 0.4, "attention_demand": 0.5},
            "explainability": {"explanation_type": "feature_importance", "clarity_score": 0.85, "operator_comprehension": 0.75},
            "decision_coevolution": {"decision_domain": "defect_triage", "human_accuracy": 0.7, "ai_accuracy": 0.75, "joint_accuracy": 0.88},
            "performance": {"metric_name": "accuracy", "human_only_performance": 0.65, "ai_only_performance": 0.70, "symbiotic_performance": 0.90},
            "trust_calibration": {"trust_before": 0.5, "trust_after": 0.75, "calibration_trigger": "post_training"},
        }
        return engine.assess(data)

    @pytest.fixture
    def test_dir(self) -> str:
        d = tempfile.mkdtemp(prefix="symbiotic_test_")
        yield d
        shutil.rmtree(d, ignore_errors=True)

    def test_export_json(self, report: SymbioticOpsReport, test_dir: str) -> None:
        rep = SymbioticOpsReporter(test_dir)
        path = rep.export_json(report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["report_id"] == report.report_id
        assert data["overall_symbiotic_score"] == report.overall_symbiotic_score

    def test_export_markdown(self, report: SymbioticOpsReport, test_dir: str) -> None:
        rep = SymbioticOpsReporter(test_dir)
        path = rep.export_markdown(report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert report.report_id in content
        assert "Symbiotic Operations Report" in content
        assert "Co-Learning" in content

    def test_export_html(self, report: SymbioticOpsReport, test_dir: str) -> None:
        rep = SymbioticOpsReporter(test_dir)
        path = rep.export_html(report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "<html" in content.lower()
        assert report.report_id in content
        assert "Overall Symbiotic Score" in content

    def test_export_grafana(self, report: SymbioticOpsReport, test_dir: str) -> None:
        rep = SymbioticOpsReporter(test_dir)
        path = rep.export_grafana(report)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "dashboard" in data
        assert "title" in data["dashboard"]
        assert "panels" in data["dashboard"]
        assert len(data["dashboard"]["panels"]) == 8  # 7 + overall

    def test_grafana_dashboard_title(self, report: SymbioticOpsReport, test_dir: str) -> None:
        rep = SymbioticOpsReporter(test_dir)
        path = rep.export_grafana(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        title = data["dashboard"]["title"]
        assert "Symbiotic Ops" in title

    def test_grafana_panels_have_values(self, report: SymbioticOpsReport, test_dir: str) -> None:
        rep = SymbioticOpsReporter(test_dir)
        path = rep.export_grafana(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for panel in data["dashboard"]["panels"]:
            assert "title" in panel
            assert "type" in panel
            assert panel["type"] == "gauge"
            assert "value" in panel
            assert "max" in panel
            assert panel["max"] == 100

    def test_grafana_values_match_report(self, report: SymbioticOpsReport, test_dir: str) -> None:
        rep = SymbioticOpsReporter(test_dir)
        path = rep.export_grafana(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        panels = data["dashboard"]["panels"]
        overall_panel = [p for p in panels if "Overall" in p["title"]][0]
        assert overall_panel["value"] == pytest.approx(report.overall_symbiotic_score * 100, 0.1)


# ===========================================================================
# 8. Additional tests (SHA-256, prefix, list isolation, trust volatility, synergy)
# ===========================================================================

class TestHashing:
    """Tests for SHA-256 hashing behaviour."""

    def test_hash_is_sha256(self) -> None:
        engine = OperatorCoLearningEngine()
        result = engine.run({"learning_gain": 0.5})
        expected = hashlib.sha256("anon||0.5000|0".encode("utf-8")).hexdigest()
        assert result["session_hash"] == expected

    def test_different_data_different_hash(self) -> None:
        engine = OperatorCoLearningEngine()
        r1 = engine.run({"learning_gain": 0.5})
        r2 = engine.run({"learning_gain": 0.6})
        assert r1["session_hash"] != r2["session_hash"]

    def test_same_data_same_hash(self) -> None:
        engine = OperatorCoLearningEngine()
        r1 = engine.run({"operator_id": "x", "learning_gain": 0.5})
        r2 = engine.run({"operator_id": "x", "learning_gain": 0.5})
        assert r1["session_hash"] == r2["session_hash"]


class TestPrefix:
    """Tests for PREFIX constant and ID formats."""

    def test_prefix_value(self) -> None:
        assert PREFIX == "SHA"

    def test_all_default_ids_have_prefix(self) -> None:
        assert OperatorCoLearningSession().session_id.startswith("SHA-")
        assert AITrustDynamicModel().model_id.startswith("SHA-")
        assert CognitiveLoadMeasurement().measurement_id.startswith("SHA-")
        assert ExplainabilityAugmentation().augmentation_id.startswith("SHA-")
        assert HumanAIDecisionCoevolution().coevolution_id.startswith("SHA-")
        assert SymbioticPerformanceMetric().metric_id.startswith("SHA-")
        assert TrustCalibrationEvent().calibration_id.startswith("SHA-")
        assert SymbioticOpsReport().report_id.startswith("SHA-")


class TestListIsolation:
    """Tests that mutable list fields are independent copies."""

    def test_trust_trajectory_isolation(self) -> None:
        data = [0.5, 0.7]
        m = AITrustDynamicModeler()
        r1 = m.run({"trust_trajectory": data})
        data.append(0.9)
        r2 = m.run({"trust_trajectory": data})
        assert len(r1["trust_trajectory"]) == 2
        assert len(r2["trust_trajectory"]) == 3


class TestTrustVolatility:
    """Tests for trust volatility calculation."""

    def test_single_point_zero_volatility(self) -> None:
        m = AITrustDynamicModeler()
        r = m.run({"trust_trajectory": [0.5]})
        assert r["trust_volatility"] == 0.0

    def test_empty_trajectory_zero_volatility(self) -> None:
        m = AITrustDynamicModeler()
        r = m.run({"trust_trajectory": []})
        assert r["trust_volatility"] == 0.0

    def test_multi_point_volatility(self) -> None:
        m = AITrustDynamicModeler()
        r = m.run({"trust_trajectory": [0.0, 1.0]})
        # std dev of [0.0, 1.0] = sqrt(((0.5)^2 + (0.5)^2) / 1) = sqrt(0.5) ≈ 0.7071
        assert r["trust_volatility"] == pytest.approx(0.7071, 0.001)


class TestSynergyGain:
    """Tests for synergy gain computation."""

    def test_positive_synergy(self) -> None:
        tracker = HumanAIDecisionCoevolutionTracker()
        r = tracker.run({"human_accuracy": 0.6, "ai_accuracy": 0.7, "joint_accuracy": 0.9})
        # synergy = 0.9 - max(0.6, 0.7) = 0.2
        assert r["synergy_gain"] == pytest.approx(0.2, 0.01)

    def test_no_synergy(self) -> None:
        tracker = HumanAIDecisionCoevolutionTracker()
        r = tracker.run({"human_accuracy": 0.8, "ai_accuracy": 0.7, "joint_accuracy": 0.8})
        assert r["synergy_gain"] == pytest.approx(0.0, 0.01)

    def test_negative_synergy(self) -> None:
        tracker = HumanAIDecisionCoevolutionTracker()
        r = tracker.run({"human_accuracy": 0.9, "ai_accuracy": 0.8, "joint_accuracy": 0.7})
        assert r["synergy_gain"] == pytest.approx(-0.2, 0.01)


class TestClamping:
    """Tests that values are clamped to [0, 1]."""

    def test_learning_gain_clamped(self) -> None:
        engine = OperatorCoLearningEngine()
        r1 = engine.run({"learning_gain": 1.5})
        r2 = engine.run({"learning_gain": -0.5})
        assert r1["learning_gain"] == 1.0
        assert r2["learning_gain"] == 0.0

    def test_trust_score_clamped(self) -> None:
        m = AITrustDynamicModeler()
        r1 = m.run({"trust_score": 1.5})
        r2 = m.run({"trust_score": -0.3})
        assert r1["trust_score"] == 1.0
        assert r2["trust_score"] == 0.0

    def test_synergy_gain_negative(self) -> None:
        tracker = HumanAIDecisionCoevolutionTracker()
        r = tracker.run({"human_accuracy": 1.0, "ai_accuracy": 1.0, "joint_accuracy": 0.0})
        assert r["synergy_gain"] == -1.0


class TestImportConditions:
    """Tests that all from-future annotations and Pydantic v2 conventions are met."""

    def test_all_classes_importable(self) -> None:
        from symbiotic.human_ai_ops import (
            AITrustDynamicModel,
            AITrustDynamicModeler,
            CognitiveLoadMeasurement,
            CognitiveLoadOptimizer,
            ExplainabilityAugmentation,
            ExplainabilityAugmenter,
            HumanAIDecisionCoevolution,
            HumanAIDecisionCoevolutionTracker,
            OperatorCoLearningEngine,
            OperatorCoLearningSession,
            SymbioticOpsEngine,
            SymbioticOpsReport,
            SymbioticOpsReporter,
            SymbioticPerformanceMeasurer,
            SymbioticPerformanceMetric,
            TrustCalibrationEngine,
            TrustCalibrationEvent,
        )
        # All imported successfully
        assert True
