from __future__ import annotations

import json
import os
import tempfile
import uuid

import pytest
from pydantic import ValidationError

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    SupraIntelligenceOrchestration,
    CollectiveCognitionEquilibrium,
    DistributedIntelligenceMetabolism,
    EcosystemAdaptiveBalancing,
    IntelligenceResiliencePropagation,
    CivilizationCoordinationStability,
    EntropyResistantGovernance,
    SupraIntelligenceEcosystemReport,
)
from ecosystem.supraintelligence.supra_orchestrator import (
    SupraIntelligenceOrchestrationEngine,
)
from ecosystem.supraintelligence.collective_equilibrium import (
    CollectiveCognitionEquilibriumAnalyzer,
)
from ecosystem.supraintelligence.intelligence_metabolism import (
    DistributedIntelligenceMetabolismMonitor,
)
from ecosystem.supraintelligence.ecosystem_balancing import (
    EcosystemAdaptiveBalancingEngine,
)
from ecosystem.supraintelligence.resilience_propagation import (
    IntelligenceResiliencePropagationEngine,
)
from ecosystem.supraintelligence.coordination_stability import (
    CivilizationCoordinationStabilityAnalyzer,
)
from ecosystem.supraintelligence.entropy_resistance import (
    EntropyResistantGovernanceEngine,
)
from ecosystem.supraintelligence.engine import (
    SupraIntelligenceEcosystemEngine,
)
from ecosystem.supraintelligence.reporter import (
    SupraIntelligenceEcosystemReporter,
)


# =============================================================================
# Schema Default Tests (8 tests)
# =============================================================================

class TestSupraIntelligenceOrchestrationDefaults:
    def test_orchestration_id_prefix(self):
        obj = SupraIntelligenceOrchestration()
        assert obj.orchestration_id.startswith(f"{PREFIX}-ORCH-")

    def test_default_values(self):
        obj = SupraIntelligenceOrchestration()
        assert obj.connected_ecosystems == []
        assert obj.orchestration_layers == 1
        assert obj.intelligence_flow_rate == 0.0
        assert obj.orchestration_health == 100.0


class TestCollectiveCognitionEquilibriumDefaults:
    def test_equilibrium_id_prefix(self):
        obj = CollectiveCognitionEquilibrium()
        assert obj.equilibrium_id.startswith(f"{PREFIX}-EQ-")

    def test_default_values(self):
        obj = CollectiveCognitionEquilibrium()
        assert obj.participating_intelligences == 1
        assert obj.cognition_load_distribution == 0.0
        assert obj.equilibrium_stability == 100.0
        assert obj.cognitive_conflict_count == 0


class TestDistributedIntelligenceMetabolismDefaults:
    def test_metabolism_id_prefix(self):
        obj = DistributedIntelligenceMetabolism()
        assert obj.metabolism_id.startswith(f"{PREFIX}-MET-")

    def test_default_values(self):
        obj = DistributedIntelligenceMetabolism()
        assert obj.intelligence_throughput == 0.0
        assert obj.energy_efficiency == 100.0
        assert obj.waste_heat_ratio == 0.0
        assert obj.metabolic_health == 100.0


class TestEcosystemAdaptiveBalancingDefaults:
    def test_balancing_id_prefix(self):
        obj = EcosystemAdaptiveBalancing()
        assert obj.balancing_id.startswith(f"{PREFIX}-BAL-")


class TestIntelligenceResiliencePropagationDefaults:
    def test_defaults(self):
        obj = IntelligenceResiliencePropagation()
        assert obj.source_ecosystem == "unknown"
        assert obj.propagation_targets == []
        assert obj.propagation_success is False


class TestCivilizationCoordinationStabilityDefaults:
    def test_coordination_id_prefix(self):
        obj = CivilizationCoordinationStability()
        assert obj.coordination_id.startswith(f"{PREFIX}-COORD-")


class TestEntropyResistantGovernanceDefaults:
    def test_defaults(self):
        obj = EntropyResistantGovernance()
        assert obj.entropy_sources == []
        assert obj.resistance_strategies == []
        assert obj.entropy_level == 0.0


class TestSupraIntelligenceEcosystemReportDefaults:
    def test_report_id_format(self):
        obj = SupraIntelligenceEcosystemReport()
        assert obj.report_id.startswith(PREFIX)
        assert obj.overall_ecosystem_score == 0.0
        assert obj.summary == ""
        assert obj.orchestration is None
        assert obj.equilibrium is None


# =============================================================================
# Component Tests (7 components x 2 tests each = 14 tests)
# =============================================================================

class TestSupraIntelligenceOrchestrationEngine:
    def test_process_empty(self):
        engine = SupraIntelligenceOrchestrationEngine()
        result = engine.process()
        assert result["connected_ecosystems"] == []
        assert result["orchestration_layers"] == 1
        assert result["orchestration_health"] >= 0.0

    def test_process_with_data(self):
        data = {
            "connected_ecosystems": ["alpha", "beta", "gamma"],
            "orchestration_layers": 3,
            "intelligence_flow_rate": 7.5,
        }
        engine = SupraIntelligenceOrchestrationEngine(data)
        result = engine.process()
        assert len(result["connected_ecosystems"]) == 3
        assert result["orchestration_layers"] == 3
        assert result["intelligence_flow_rate"] > 0.0

    def test_to_schema(self):
        engine = SupraIntelligenceOrchestrationEngine()
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, SupraIntelligenceOrchestration)
        assert schema.orchestration_id == result["orchestration_id"]


class TestCollectiveCognitionEquilibriumAnalyzer:
    def test_process_with_conflicts(self):
        data = {
            "participating_intelligences": 5,
            "cognition_load_distribution": 0.3,
            "cognitive_conflict_count": 10,
        }
        analyzer = CollectiveCognitionEquilibriumAnalyzer(data)
        result = analyzer.process()
        assert result["participating_intelligences"] == 5
        assert result["cognitive_conflict_count"] == 10
        assert result["equilibrium_stability"] < 100.0

    def test_to_schema(self):
        analyzer = CollectiveCognitionEquilibriumAnalyzer()
        result = analyzer.process()
        schema = analyzer.to_schema(result)
        assert isinstance(schema, CollectiveCognitionEquilibrium)


class TestDistributedIntelligenceMetabolismMonitor:
    def test_process_with_waste_heat(self):
        data = {
            "intelligence_throughput": 500.0,
            "energy_efficiency": 85.0,
            "waste_heat_ratio": 0.25,
        }
        monitor = DistributedIntelligenceMetabolismMonitor(data)
        result = monitor.process()
        assert result["intelligence_throughput"] == 500.0
        assert result["waste_heat_ratio"] == 0.25
        assert result["metabolic_health"] < 100.0

    def test_to_schema(self):
        monitor = DistributedIntelligenceMetabolismMonitor()
        result = monitor.process()
        schema = monitor.to_schema(result)
        assert isinstance(schema, DistributedIntelligenceMetabolism)


class TestEcosystemAdaptiveBalancingEngine:
    def test_process_with_triggers(self):
        data = {
            "adaptation_triggers": ["overload", "imbalance", "drift"],
            "balancing_actions": 5,
            "adaptation_success_rate": 90.0,
        }
        engine = EcosystemAdaptiveBalancingEngine(data)
        result = engine.process()
        assert len(result["adaptation_triggers"]) == 3
        assert result["balancing_actions"] == 5
        assert result["homeostasis_index"] > 0.0

    def test_to_schema(self):
        engine = EcosystemAdaptiveBalancingEngine()
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, EcosystemAdaptiveBalancing)


class TestIntelligenceResiliencePropagationEngine:
    def test_process_produces_hash(self):
        data = {
            "source_ecosystem": "prime-alpha",
            "propagation_targets": ["beta", "gamma"],
            "resilience_transfer_pct": 75.0,
            "propagation_success": True,
        }
        engine = IntelligenceResiliencePropagationEngine(data)
        result = engine.process()
        assert "propagation_hash" in result
        assert len(result["propagation_hash"]) == 64
        assert result["propagation_success"] is True

    def test_to_schema(self):
        engine = IntelligenceResiliencePropagationEngine()
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, IntelligenceResiliencePropagation)
        assert schema.resilience_id == result["resilience_id"]


class TestCivilizationCoordinationStabilityAnalyzer:
    def test_process_with_latency(self):
        data = {
            "coordinated_civilizations": 12,
            "sync_accuracy_pct": 95.0,
            "coordination_latency_ms": 50.0,
        }
        analyzer = CivilizationCoordinationStabilityAnalyzer(data)
        result = analyzer.process()
        assert result["coordinated_civilizations"] == 12
        assert result["stability_margin"] > 0.0

    def test_to_schema(self):
        analyzer = CivilizationCoordinationStabilityAnalyzer()
        result = analyzer.process()
        schema = analyzer.to_schema(result)
        assert isinstance(schema, CivilizationCoordinationStability)


class TestEntropyResistantGovernanceEngine:
    def test_process_with_strategies(self):
        data = {
            "entropy_sources": ["information_decay", "signal_noise"],
            "resistance_strategies": ["redundancy", "error_correction", "diversity"],
            "entropy_level": 0.4,
        }
        engine = EntropyResistantGovernanceEngine(data)
        result = engine.process()
        assert len(result["resistance_strategies"]) == 3
        assert result["entropy_level"] == 0.4
        assert result["governance_robustness"] > 0.0

    def test_to_schema(self):
        engine = EntropyResistantGovernanceEngine()
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, EntropyResistantGovernance)


# =============================================================================
# Engine Tests (3 tests)
# =============================================================================

class TestSupraIntelligenceEcosystemEngine:
    def test_singleton_returns_same_instance(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        e1 = SupraIntelligenceEcosystemEngine.get_instance()
        e2 = SupraIntelligenceEcosystemEngine.get_instance()
        assert e1 is e2

    def test_singleton_direct_init_raises(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        _ = SupraIntelligenceEcosystemEngine.get_instance()
        with pytest.raises(RuntimeError):
            SupraIntelligenceEcosystemEngine()

    def test_assess_empty_data(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        engine = SupraIntelligenceEcosystemEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, SupraIntelligenceEcosystemReport)
        assert report.report_id.startswith(PREFIX)
        assert report.orchestration is not None
        assert report.overall_ecosystem_score >= 0.0
        assert len(report.summary) > 0

    def test_assess_full_data(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        engine = SupraIntelligenceEcosystemEngine.get_instance()
        data = {
            "orchestration": {
                "connected_ecosystems": ["a", "b", "c"],
                "orchestration_layers": 5,
                "intelligence_flow_rate": 8.0,
            },
            "equilibrium": {
                "participating_intelligences": 20,
                "cognition_load_distribution": 0.05,
                "cognitive_conflict_count": 3,
            },
            "metabolism": {
                "intelligence_throughput": 1000.0,
                "energy_efficiency": 95.0,
                "waste_heat_ratio": 0.05,
            },
            "balancing": {
                "adaptation_triggers": ["t1"],
                "balancing_actions": 10,
                "adaptation_success_rate": 98.0,
            },
            "resilience": {
                "source_ecosystem": "hub",
                "propagation_targets": ["target1", "target2"],
                "resilience_transfer_pct": 88.0,
                "propagation_success": True,
            },
            "coordination": {
                "coordinated_civilizations": 50,
                "sync_accuracy_pct": 99.9,
                "coordination_latency_ms": 1.0,
            },
            "entropy_governance": {
                "entropy_sources": ["decay"],
                "resistance_strategies": ["redundancy", "diversity"],
                "entropy_level": 0.1,
            },
        }
        report = engine.assess(data)
        assert report.orchestration is not None
        assert len(report.orchestration.connected_ecosystems) == 3
        assert report.equilibrium is not None
        assert report.equilibrium.participating_intelligences == 20
        assert report.metabolism is not None
        assert report.metabolism.intelligence_throughput == 1000.0
        assert report.resilience is not None
        assert report.resilience.propagation_success is True
        assert report.coordination is not None
        assert report.coordination.coordinated_civilizations == 50
        assert report.entropy_governance is not None
        assert len(report.entropy_governance.resistance_strategies) == 2
        assert report.overall_ecosystem_score > 0.0

    def test_reset_instance(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        e1 = SupraIntelligenceEcosystemEngine.get_instance()
        SupraIntelligenceEcosystemEngine.reset_instance()
        e2 = SupraIntelligenceEcosystemEngine.get_instance()
        assert e1 is not e2


# =============================================================================
# Reporter Tests (3 tests)
# =============================================================================

class TestSupraIntelligenceEcosystemReporter:
    def test_export_json_returns_string(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        reporter = SupraIntelligenceEcosystemReporter()
        result = reporter.export_json({})
        assert isinstance(result, str)
        parsed = json.loads(result)
        assert "report_id" in parsed
        assert parsed["report_id"].startswith(PREFIX)

    def test_export_markdown_returns_string(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        reporter = SupraIntelligenceEcosystemReporter()
        result = reporter.export_markdown({})
        assert isinstance(result, str)
        assert result.startswith("# SupraIntelligence Ecosystem Report")
        assert "## Summary" in result

    def test_export_html_returns_string(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        reporter = SupraIntelligenceEcosystemReporter()
        result = reporter.export_html({})
        assert isinstance(result, str)
        assert "<!DOCTYPE html>" in result
        assert "<title>SupraIntelligence Ecosystem Report</title>" in result

    def test_export_json_to_file(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        reporter = SupraIntelligenceEcosystemReporter()
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = reporter.export_json({}, output_dir=tmpdir)
            assert os.path.isfile(filepath)
            assert filepath.endswith(".json")
            with open(filepath, "r", encoding="utf-8") as f:
                content = json.loads(f.read())
            assert "report_id" in content

    def test_export_markdown_to_file(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        reporter = SupraIntelligenceEcosystemReporter()
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = reporter.export_markdown({}, output_dir=tmpdir)
            assert os.path.isfile(filepath)
            assert filepath.endswith(".md")
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "SupraIntelligence Ecosystem Report" in content

    def test_export_html_to_file(self):
        SupraIntelligenceEcosystemEngine.reset_instance()
        reporter = SupraIntelligenceEcosystemReporter()
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = reporter.export_html({}, output_dir=tmpdir)
            assert os.path.isfile(filepath)
            assert filepath.endswith(".html")
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content


# =============================================================================
# Pydantic Validation Tests
# =============================================================================

class TestPydanticValidation:
    def test_orchestration_health_bounds(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            SupraIntelligenceOrchestration(orchestration_health=150.0)

    def test_equilibrium_stability_bounds(self):
        obj = CollectiveCognitionEquilibrium(equilibrium_stability=0.0)
        assert obj.equilibrium_stability == 0.0

    def test_report_json_serialization(self):
        report = SupraIntelligenceEcosystemReport(
            overall_ecosystem_score=85.5,
            summary="Test summary",
        )
        raw = report.model_dump_json()
        parsed = json.loads(raw)
        assert parsed["overall_ecosystem_score"] == 85.5
        assert parsed["summary"] == "Test summary"

    def test_report_id_is_unique(self):
        r1 = SupraIntelligenceEcosystemReport()
        r2 = SupraIntelligenceEcosystemReport()
        assert r1.report_id != r2.report_id

    def test_mutable_defaults_are_independent(self):
        o1 = SupraIntelligenceOrchestration()
        o2 = SupraIntelligenceOrchestration()
        o1.connected_ecosystems.append("test")
        assert o2.connected_ecosystems == []

    def test_resilience_propagation_defaults(self):
        obj = IntelligenceResiliencePropagation()
        assert obj.resilience_id.startswith(f"{PREFIX}-RES-")
        assert obj.resilience_transfer_pct == 0.0


# =============================================================================
# __version__ attribute tests
# =============================================================================

class TestVersionAttribute:
    def test_schemas_have_version(self):
        assert SupraIntelligenceOrchestration.__version__ == "1.0.0"
        assert CollectiveCognitionEquilibrium.__version__ == "1.0.0"
        assert DistributedIntelligenceMetabolism.__version__ == "1.0.0"
        assert EcosystemAdaptiveBalancing.__version__ == "1.0.0"
        assert IntelligenceResiliencePropagation.__version__ == "1.0.0"
        assert CivilizationCoordinationStability.__version__ == "1.0.0"
        assert EntropyResistantGovernance.__version__ == "1.0.0"
        assert SupraIntelligenceEcosystemReport.__version__ == "1.0.0"


class TestPrefixConstant:
    def test_prefix_is_esi(self):
        assert PREFIX == "ESI"
