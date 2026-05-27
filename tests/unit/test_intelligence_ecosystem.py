"""Tests for intelligence/ecosystem package — ~28 tests."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime

import pytest

# Ensure project root is on path
sys.path.insert(0, "D:\\AI_zzzn\\quality-ai-copilot")

from intelligence.ecosystem.schemas import (  # noqa: E402
    AdaptiveIntelligenceEvolution,
    CivilizationCoordination,
    CrossEnterpriseCognition,
    EcosystemEntropy,
    EcosystemEquilibrium,
    FederatedIntelligenceEcology,
    IntelligenceEcosystemReport,
    KnowledgeBiodiversity,
)
from intelligence.ecosystem.federated_ecology import (  # noqa: E402
    FederatedIntelligenceEcologyAnalyzer,
)
from intelligence.ecosystem.cross_enterprise import (  # noqa: E402
    CrossEnterpriseCognitionEngine,
)
from intelligence.ecosystem.adaptive_evolution import (  # noqa: E402
    AdaptiveIntelligenceEvolutionEngine,
)
from intelligence.ecosystem.ecosystem_equilibrium import (  # noqa: E402
    EcosystemEquilibriumAnalyzer,
)
from intelligence.ecosystem.knowledge_biodiversity import (  # noqa: E402
    KnowledgeBiodiversityAnalyzer,
)
from intelligence.ecosystem.ecosystem_entropy import (  # noqa: E402
    EcosystemEntropyMonitor,
)
from intelligence.ecosystem.civilization_coordination import (  # noqa: E402
    CivilizationCoordinationEngine,
)
from intelligence.ecosystem.engine import IntelligenceEcosystemEngine  # noqa: E402
from intelligence.ecosystem.reporter import IntelligenceEcosystemReporter  # noqa: E402


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def reset_engine_singleton():
    """Reset the engine singleton before each test to ensure isolation."""
    IntelligenceEcosystemEngine.reset_instance()
    yield
    IntelligenceEcosystemEngine.reset_instance()


def _make_sample_data():
    """Return a full sample data dict for use in engine assess tests."""
    return {
        "ecology_data": {
            "ecology_id": "ECO-TEST0001",
            "federated_entities": 5,
            "cross_entity_flow_rate": 0.75,
            "tenant_isolation_pct": 0.90,
        },
        "cross_enterprise_data": {
            "cognition_id": "COG-TEST0001",
            "source_enterprise": "Alpha_Corp",
            "target_enterprise": "Beta_Labs",
            "cognition_type": "semantic_transfer",
            "propagation_trust_score": 0.88,
        },
        "evolution_data": {
            "evolution_id": "EVO-TEST0001",
            "base_capability": "text_understanding",
            "evolved_capability": "multimodal_reasoning",
            "evolution_rate": 0.65,
            "generation_count": 3,
            "mutation_signature": "cross-attention-fusion",
        },
        "equilibrium_data": {
            "equilibrium_id": "EQB-TEST0001",
            "ecosystem_size": 12,
            "equilibrium_score": 0.82,
            "perturbation_count": 2,
            "recovery_time_ms": 150.0,
        },
        "biodiversity_data": {
            "biodiversity_id": "BIO-TEST0001",
            "knowledge_domains": ["NLP", "CV", "RL", "Graph"],
            "domain_distribution": {"NLP": 0.35, "CV": 0.30, "RL": 0.20, "Graph": 0.15},
        },
        "entropy_data": {
            "entropy_id": "ENT-TEST0001",
            "entropy_level": 0.25,
            "contributing_factors": ["noise_in_data"],
            "mitigation_actions": ["regularization"],
        },
        "coordination_data": {
            "coordination_id": "CRD-TEST0001",
            "coordinating_entities": 8,
            "coordination_protocol": "consensus",
            "sync_latency_ms": 50.0,
            "conflict_resolution_rate": 0.92,
        },
    }


# ===========================================================================
# Schema default tests (8)
# ===========================================================================


class TestSchemaDefaults:
    """Test default values and construction of all 8 Pydantic models."""

    def test_federated_intelligence_ecology_defaults(self):
        obj = FederatedIntelligenceEcology()
        assert obj.ecology_id == "ECO-00000000"
        assert obj.federated_entities == 0
        assert obj.intelligence_diversity_index == 0.0
        assert obj.cross_entity_flow_rate == 0.0
        assert obj.ecological_health == 0.0
        assert obj.tenant_isolation_pct == 0.0

    def test_cross_enterprise_cognition_defaults(self):
        obj = CrossEnterpriseCognition()
        assert obj.cognition_id == "COG-00000000"
        assert obj.source_enterprise == ""
        assert obj.target_enterprise == ""
        assert obj.cognition_type == ""
        assert obj.shared_intelligence_hash == ""
        assert obj.propagation_trust_score == 0.0

    def test_adaptive_intelligence_evolution_defaults(self):
        obj = AdaptiveIntelligenceEvolution()
        assert obj.evolution_id == "EVO-00000000"
        assert obj.base_capability == ""
        assert obj.evolved_capability == ""
        assert obj.evolution_rate == 0.0
        assert obj.fitness_score == 0.0
        assert obj.generation_count == 0
        assert obj.mutation_signature == ""

    def test_ecosystem_equilibrium_defaults(self):
        obj = EcosystemEquilibrium()
        assert obj.equilibrium_id == "EQB-00000000"
        assert obj.ecosystem_size == 0
        assert obj.equilibrium_score == 0.0
        assert obj.perturbation_count == 0
        assert obj.recovery_time_ms == 0.0
        assert obj.stability_margin == 0.0

    def test_knowledge_biodiversity_defaults(self):
        obj = KnowledgeBiodiversity()
        assert obj.biodiversity_id == "BIO-00000000"
        assert obj.knowledge_domains == []
        assert obj.domain_distribution == {}
        assert obj.biodiversity_index == 0.0
        assert obj.at_risk_domains == []

    def test_ecosystem_entropy_defaults(self):
        obj = EcosystemEntropy()
        assert obj.entropy_id == "ENT-00000000"
        assert obj.entropy_level == 0.0
        assert obj.entropy_trend == "stable"
        assert obj.contributing_factors == []
        assert obj.mitigation_actions == []
        assert isinstance(obj.monitored_at, datetime)

    def test_civilization_coordination_defaults(self):
        obj = CivilizationCoordination()
        assert obj.coordination_id == "CRD-00000000"
        assert obj.coordinating_entities == 0
        assert obj.coordination_protocol == ""
        assert obj.sync_latency_ms == 0.0
        assert obj.coordination_health == 0.0
        assert obj.conflict_resolution_rate == 0.0

    def test_intelligence_ecosystem_report_defaults(self):
        obj = IntelligenceEcosystemReport()
        assert obj.report_id == "IEC-00000000"
        assert isinstance(obj.generated_at, datetime)
        assert isinstance(obj.ecology, FederatedIntelligenceEcology)
        assert obj.cross_enterprise_cognitions == []
        assert obj.evolutions == []
        assert obj.equilibria == []
        assert obj.biodiversities == []
        assert obj.entropies == []
        assert obj.coordinations == []
        assert obj.overall_ecosystem_score == 0.0
        assert obj.summary == ""


# ===========================================================================
# Component tests (10)
# ===========================================================================


class TestFederatedIntelligenceEcologyAnalyzer:
    """Tests for FederatedIntelligenceEcologyAnalyzer."""

    def test_analyze_with_data(self):
        analyzer = FederatedIntelligenceEcologyAnalyzer()
        data = {
            "ecology_id": "ECO-001",
            "federated_entities": 5,
            "cross_entity_flow_rate": 0.8,
            "tenant_isolation_pct": 0.9,
        }
        result = analyzer.analyze(data)
        assert result["ecology_id"] == "ECO-001"
        assert result["federated_entities"] == 5
        assert result["cross_entity_flow_rate"] == 0.8
        assert result["tenant_isolation_pct"] == 0.9
        assert result["intelligence_diversity_index"] > 0
        assert result["ecological_health"] > 0

    def test_analyze_with_none(self):
        analyzer = FederatedIntelligenceEcologyAnalyzer()
        result = analyzer.analyze(None)
        assert result["ecology_id"] == "ECO-00000000"
        assert result["federated_entities"] == 1
        assert result["cross_entity_flow_rate"] == 0.0
        assert result["tenant_isolation_pct"] == 0.0

    def test_to_schema(self):
        analyzer = FederatedIntelligenceEcologyAnalyzer()
        data = {
            "ecology_id": "ECO-001",
            "federated_entities": 3,
            "cross_entity_flow_rate": 0.6,
            "tenant_isolation_pct": 0.85,
        }
        result = analyzer.analyze(data)
        schema = analyzer.to_schema(result)
        assert isinstance(schema, FederatedIntelligenceEcology)
        assert schema.ecology_id == "ECO-001"
        assert schema.federated_entities == 3


class TestCrossEnterpriseCognitionEngine:
    """Tests for CrossEnterpriseCognitionEngine."""

    def test_exchange_with_data(self):
        engine = CrossEnterpriseCognitionEngine()
        data = {
            "cognition_id": "COG-001",
            "source_enterprise": "Alpha",
            "target_enterprise": "Beta",
            "cognition_type": "reasoning",
            "propagation_trust_score": 0.9,
        }
        result = engine.exchange(data)
        assert result["cognition_id"] == "COG-001"
        assert result["source_enterprise"] == "Alpha"
        assert result["target_enterprise"] == "Beta"
        assert result["cognition_type"] == "reasoning"
        assert result["propagation_trust_score"] == 0.9
        # Verify hash is a valid SHA-256 hex string
        assert len(result["shared_intelligence_hash"]) == 64
        assert all(c in "0123456789abcdef" for c in result["shared_intelligence_hash"])

    def test_exchange_with_none(self):
        engine = CrossEnterpriseCognitionEngine()
        result = engine.exchange(None)
        assert result["cognition_id"] == "COG-00000000"
        assert result["source_enterprise"] == ""
        assert result["target_enterprise"] == ""
        assert len(result["shared_intelligence_hash"]) == 64

    def test_hash_is_sha256_deterministic(self):
        engine = CrossEnterpriseCognitionEngine()
        data = {
            "source_enterprise": "A",
            "target_enterprise": "B",
            "cognition_type": "inference",
        }
        result1 = engine.exchange(data)
        result2 = engine.exchange(data)
        assert result1["shared_intelligence_hash"] == result2["shared_intelligence_hash"]

        # Verify against manual sha256
        expected_hash = hashlib.sha256(b"A:B:inference").hexdigest()
        assert result1["shared_intelligence_hash"] == expected_hash

    def test_to_schema(self):
        engine = CrossEnterpriseCognitionEngine()
        data = {
            "cognition_id": "COG-002",
            "source_enterprise": "X",
            "target_enterprise": "Y",
            "cognition_type": "transfer",
            "propagation_trust_score": 0.75,
        }
        result = engine.exchange(data)
        schema = engine.to_schema(result)
        assert isinstance(schema, CrossEnterpriseCognition)
        assert schema.cognition_id == "COG-002"


class TestAdaptiveIntelligenceEvolutionEngine:
    """Tests for AdaptiveIntelligenceEvolutionEngine."""

    def test_evolve_with_data(self):
        engine = AdaptiveIntelligenceEvolutionEngine()
        data = {
            "evolution_id": "EVO-001",
            "base_capability": "text",
            "evolved_capability": "code",
            "evolution_rate": 0.5,
            "generation_count": 4,
            "mutation_signature": "dropout-variant",
        }
        result = engine.evolve(data)
        assert result["evolution_id"] == "EVO-001"
        assert result["fitness_score"] > 0
        # fitness = min(1.0, 0.5 * (1.0 + 0.1 * 4)) = min(1.0, 0.5 * 1.4) = 0.7
        assert result["fitness_score"] == 0.7

    def test_evolve_with_none(self):
        engine = AdaptiveIntelligenceEvolutionEngine()
        result = engine.evolve(None)
        assert result["evolution_id"] == "EVO-00000000"
        assert result["fitness_score"] == 0.0
        assert result["generation_count"] == 0

    def test_to_schema(self):
        engine = AdaptiveIntelligenceEvolutionEngine()
        data = {
            "evolution_id": "EVO-002",
            "base_capability": "vision",
            "evolved_capability": "super_vision",
            "evolution_rate": 0.8,
            "generation_count": 2,
            "mutation_signature": "attention-head-prune",
        }
        result = engine.evolve(data)
        schema = engine.to_schema(result)
        assert isinstance(schema, AdaptiveIntelligenceEvolution)
        assert schema.evolution_id == "EVO-002"
        assert schema.fitness_score > 0


class TestEcosystemEquilibriumAnalyzer:
    """Tests for EcosystemEquilibriumAnalyzer."""

    def test_analyze_with_data(self):
        analyzer = EcosystemEquilibriumAnalyzer()
        data = {
            "equilibrium_id": "EQB-001",
            "ecosystem_size": 10,
            "equilibrium_score": 0.8,
            "perturbation_count": 1,
            "recovery_time_ms": 200.0,
        }
        result = analyzer.analyze(data)
        assert result["equilibrium_id"] == "EQB-001"
        # stability = 0.8 / (1.0 + 200/1000) - 0.05 = 0.8/1.2 - 0.05 = 0.6667 - 0.05 = 0.6167
        assert 0.6 < result["stability_margin"] < 0.7

    def test_analyze_zero_recovery_time(self):
        analyzer = EcosystemEquilibriumAnalyzer()
        data = {
            "equilibrium_id": "EQB-002",
            "ecosystem_size": 5,
            "equilibrium_score": 0.9,
            "perturbation_count": 0,
            "recovery_time_ms": 0.0,
        }
        result = analyzer.analyze(data)
        # No recovery time penalty, no perturbation penalty -> stability = equilibrium_score
        assert result["stability_margin"] == 0.9

    def test_to_schema(self):
        analyzer = EcosystemEquilibriumAnalyzer()
        data = {"equilibrium_id": "EQB-003"}
        result = analyzer.analyze(data)
        schema = analyzer.to_schema(result)
        assert isinstance(schema, EcosystemEquilibrium)
        assert schema.equilibrium_id == "EQB-003"


class TestKnowledgeBiodiversityAnalyzer:
    """Tests for KnowledgeBiodiversityAnalyzer."""

    def test_analyze_with_data(self):
        analyzer = KnowledgeBiodiversityAnalyzer()
        data = {
            "biodiversity_id": "BIO-001",
            "knowledge_domains": ["NLP", "CV", "RL", "Graph"],
            "domain_distribution": {"NLP": 0.35, "CV": 0.30, "RL": 0.20, "Graph": 0.15},
        }
        result = analyzer.analyze(data)
        assert result["biodiversity_id"] == "BIO-001"
        assert result["biodiversity_index"] > 0
        assert len(result["knowledge_domains"]) == 4

    def test_analyze_empty_domains(self):
        analyzer = KnowledgeBiodiversityAnalyzer()
        result = analyzer.analyze({})
        assert result["biodiversity_index"] == 0.0
        assert result["at_risk_domains"] == []

    def test_to_schema(self):
        analyzer = KnowledgeBiodiversityAnalyzer()
        data = {
            "biodiversity_id": "BIO-002",
            "knowledge_domains": ["A", "B", "C"],
            "domain_distribution": {"A": 0.5, "B": 0.3, "C": 0.2},
        }
        result = analyzer.analyze(data)
        schema = analyzer.to_schema(result)
        assert isinstance(schema, KnowledgeBiodiversity)
        assert schema.biodiversity_id == "BIO-002"


class TestEcosystemEntropyMonitor:
    """Tests for EcosystemEntropyMonitor."""

    def test_monitor_decreasing_trend(self):
        monitor = EcosystemEntropyMonitor()
        data = {"entropy_id": "ENT-001", "entropy_level": 0.1}
        result = monitor.monitor(data)
        assert result["entropy_trend"] == "decreasing"

    def test_monitor_stable_trend(self):
        monitor = EcosystemEntropyMonitor()
        data = {"entropy_id": "ENT-002", "entropy_level": 0.5}
        result = monitor.monitor(data)
        assert result["entropy_trend"] == "stable"

    def test_monitor_increasing_trend(self):
        monitor = EcosystemEntropyMonitor()
        data = {"entropy_id": "ENT-003", "entropy_level": 0.8}
        result = monitor.monitor(data)
        assert result["entropy_trend"] == "increasing"

    def test_to_schema(self):
        monitor = EcosystemEntropyMonitor()
        data = {"entropy_id": "ENT-004", "entropy_level": 0.4}
        result = monitor.monitor(data)
        schema = monitor.to_schema(result)
        assert isinstance(schema, EcosystemEntropy)
        assert schema.entropy_id == "ENT-004"
        assert isinstance(schema.monitored_at, datetime)


class TestCivilizationCoordinationEngine:
    """Tests for CivilizationCoordinationEngine."""

    def test_coordinate_with_data(self):
        engine = CivilizationCoordinationEngine()
        data = {
            "coordination_id": "CRD-001",
            "coordinating_entities": 8,
            "coordination_protocol": "consensus",
            "sync_latency_ms": 50.0,
            "conflict_resolution_rate": 0.92,
        }
        result = engine.coordinate(data)
        assert result["coordination_id"] == "CRD-001"
        assert 0 < result["coordination_health"] <= 1.0

    def test_coordinate_with_none(self):
        engine = CivilizationCoordinationEngine()
        result = engine.coordinate(None)
        assert result["coordination_id"] == "CRD-00000000"
        assert result["coordination_health"] == 0.0

    def test_to_schema(self):
        engine = CivilizationCoordinationEngine()
        data = {"coordination_id": "CRD-002"}
        result = engine.coordinate(data)
        schema = engine.to_schema(result)
        assert isinstance(schema, CivilizationCoordination)
        assert schema.coordination_id == "CRD-002"


# ===========================================================================
# Engine tests (4)
# ===========================================================================


class TestIntelligenceEcosystemEngine:
    """Tests for the singleton IntelligenceEcosystemEngine."""

    def test_singleton_same_instance(self):
        IntelligenceEcosystemEngine.reset_instance()
        e1 = IntelligenceEcosystemEngine()
        e2 = IntelligenceEcosystemEngine()
        assert e1 is e2

    def test_singleton_after_reset(self):
        IntelligenceEcosystemEngine.reset_instance()
        e1 = IntelligenceEcosystemEngine()
        IntelligenceEcosystemEngine.reset_instance()
        e2 = IntelligenceEcosystemEngine()
        assert e1 is not e2

    def test_assess_with_full_data(self):
        IntelligenceEcosystemEngine.reset_instance()
        engine = IntelligenceEcosystemEngine()
        data = _make_sample_data()
        report = engine.assess(data)
        assert isinstance(report, IntelligenceEcosystemReport)
        assert report.report_id.startswith("IEC-")
        # Verify ID format: IEC-YYYYMMDD-HHMMSS-xxxxxxxx
        parts = report.report_id.split("-")
        assert len(parts) == 4  # IEC, YYYYMMDD, HHMMSS, xxxxxxxx
        assert parts[0] == "IEC"
        assert len(parts[3]) == 8
        assert isinstance(report.ecology, FederatedIntelligenceEcology)
        assert len(report.cross_enterprise_cognitions) == 1
        assert len(report.evolutions) == 1
        assert len(report.equilibria) == 1
        assert len(report.biodiversities) == 1
        assert len(report.entropies) == 1
        assert len(report.coordinations) == 1
        assert 0 <= report.overall_ecosystem_score <= 1.0
        assert len(report.summary) > 0

    def test_assess_with_empty_data(self):
        IntelligenceEcosystemEngine.reset_instance()
        engine = IntelligenceEcosystemEngine()
        report = engine.assess({})
        assert isinstance(report, IntelligenceEcosystemReport)
        assert report.report_id.startswith("IEC-")
        assert report.overall_ecosystem_score is not None


# ===========================================================================
# Reporter tests (4)
# ===========================================================================


class TestIntelligenceEcosystemReporter:
    """Tests for the IntelligenceEcosystemReporter."""

    @pytest.fixture
    def report(self):
        IntelligenceEcosystemEngine.reset_instance()
        engine = IntelligenceEcosystemEngine()
        return engine.assess(_make_sample_data())

    def test_export_json(self, report):
        reporter = IntelligenceEcosystemReporter()
        result = reporter.export_json(report)
        assert isinstance(result, str)
        # Should be valid JSON
        parsed = json.loads(result)
        assert parsed["report_id"].startswith("IEC-")
        assert "ecology" in parsed
        assert "overall_ecosystem_score" in parsed

    def test_export_markdown(self, report):
        reporter = IntelligenceEcosystemReporter()
        result = reporter.export_markdown(report)
        assert isinstance(result, str)
        assert "# Intelligence Ecosystem Report" in result
        assert "**Report ID:**" in result
        assert "## Summary" in result
        assert report.report_id in result

    def test_export_html(self, report):
        reporter = IntelligenceEcosystemReporter()
        result = reporter.export_html(report)
        assert isinstance(result, str)
        assert "<!DOCTYPE html>" in result
        assert "<title>Intelligence Ecosystem Report</title>" in result
        assert report.report_id in result

    def test_export_grafana_json(self, report):
        reporter = IntelligenceEcosystemReporter()
        result = reporter.export_grafana_json(report)
        assert isinstance(result, str)
        parsed = json.loads(result)
        assert "dashboard" in parsed
        assert "report_id" in parsed
        assert len(parsed["dashboard"]["panels"]) > 0
