"""Unit tests for civilization.human_symbiosis package."""
from __future__ import annotations

import json
import os
import tempfile

import pytest

from civilization.human_symbiosis.collaboration import LargeScaleCollaborationOrchestrator
from civilization.human_symbiosis.global_trust import GlobalOperationalTrustModeler
from civilization.human_symbiosis.decision_health import CognitiveLoadDecisionHealthMonitor
from civilization.human_symbiosis.societal_impact import AISocietalImpactGovernanceEngine
from civilization.human_symbiosis.human_sovereignty import HumanSovereigntyReinforcementEngine
from civilization.human_symbiosis.civilization_learning import CivilizationScaleCoLearningEngine
from civilization.human_symbiosis.cross_cultural_trust import CrossCulturalTrustDynamicsModeler
from civilization.human_symbiosis.engine import HumanCivilizationSymbiosisEngine
from civilization.human_symbiosis.reporter import HumanCivilizationSymbiosisReporter
from civilization.human_symbiosis.schemas import (
    PREFIX,
    LargeScaleHumanAICollaboration,
    GlobalOperationalTrustModel,
    CognitiveLoadDecisionHealth,
    AISocietalImpactGovernance,
    HumanSovereigntyReinforcement,
    CivilizationScaleCoLearning,
    CrossCulturalTrustDynamics,
    HumanCivilizationSymbiosisReport,
)


# ===========================================================================
# 1. Schema default tests (8 schemas + 1 version test)
# ===========================================================================

class TestLargeScaleHumanAICollaborationDefaults:
    def test_default_values(self) -> None:
        obj = LargeScaleHumanAICollaboration()
        assert obj.collaboration_id.startswith(f"{PREFIX}-LC-")
        assert obj.collaboration_domain == ""
        assert obj.human_population_estimate == 0
        assert obj.ai_agents_count == 0
        assert obj.collaboration_modality == ""
        assert obj.synergy_score == 0.0
        assert obj.human_agency_preservation == 0.0
        assert obj.collaboration_outcomes == []
        assert obj.collaboration_hash == ""

    def test_version_field(self) -> None:
        obj = LargeScaleHumanAICollaboration()
        assert obj.__version__ == "1.0.0"

    def test_custom_values(self) -> None:
        obj = LargeScaleHumanAICollaboration(
            collaboration_domain="Healthcare",
            human_population_estimate=1000000,
            ai_agents_count=5000,
            collaboration_modality="Hybrid",
            synergy_score=0.75,
            human_agency_preservation=0.85,
            collaboration_outcomes=["Improved diagnostics", "Reduced wait times"],
        )
        assert obj.collaboration_domain == "Healthcare"
        assert obj.human_population_estimate == 1000000
        assert obj.ai_agents_count == 5000
        assert obj.synergy_score == 0.75
        assert len(obj.collaboration_outcomes) == 2


class TestGlobalOperationalTrustModelDefaults:
    def test_default_values(self) -> None:
        obj = GlobalOperationalTrustModel()
        assert obj.trust_id.startswith(f"{PREFIX}-GT-")
        assert obj.trust_domain == ""
        assert obj.population_segment == ""
        assert obj.trust_index == 0.0
        assert obj.trust_velocity == 0.0
        assert obj.trust_volatility == 0.0
        assert obj.erosion_events_detected == 0
        assert obj.trust_restoration_capacity == 0.0
        assert obj.trust_hash == ""


class TestCognitiveLoadDecisionHealthDefaults:
    def test_default_values(self) -> None:
        obj = CognitiveLoadDecisionHealth()
        assert obj.health_id.startswith(f"{PREFIX}-DH-")
        assert obj.decision_maker_role == ""
        assert obj.cognitive_load_index == 0.0
        assert obj.decision_quality_score == 0.0
        assert obj.fatigue_indicators == []
        assert obj.intervention_recommended is False
        assert obj.decision_latency_ms == 0
        assert obj.error_rate == 0.0
        assert obj.health_hash == ""


class TestAISocietalImpactGovernanceDefaults:
    def test_default_values(self) -> None:
        obj = AISocietalImpactGovernance()
        assert obj.governance_id.startswith(f"{PREFIX}-AI-")
        assert obj.impact_domain == ""
        assert obj.affected_population_segments == []
        assert obj.positive_impact_score == 0.0
        assert obj.negative_impact_score == 0.0
        assert obj.mitigation_strategies == []
        assert obj.stakeholder_consensus_level == 0.0
        assert obj.regulatory_compliance_score == 0.0
        assert obj.governance_hash == ""


class TestHumanSovereigntyReinforcementDefaults:
    def test_default_values(self) -> None:
        obj = HumanSovereigntyReinforcement()
        assert obj.sovereignty_id.startswith(f"{PREFIX}-HS-")
        assert obj.sovereignty_domain == ""
        assert obj.human_override_mechanisms == []
        assert obj.override_success_rate == 0.0
        assert obj.ai_decision_reversal_count == 0
        assert obj.human_decision_primacy_index == 0.0
        assert obj.sovereign_gate_count == 0
        assert obj.reinforcement_effectiveness == 0.0
        assert obj.sovereignty_hash == ""


class TestCivilizationScaleCoLearningDefaults:
    def test_default_values(self) -> None:
        obj = CivilizationScaleCoLearning()
        assert obj.learning_id.startswith(f"{PREFIX}-CL-")
        assert obj.learning_domain == ""
        assert obj.participating_population == 0
        assert obj.knowledge_retention_rate == 0.0
        assert obj.skill_transfer_effectiveness == 0.0
        assert obj.cross_generational_transfer == 0.0
        assert obj.collective_intelligence_gain == 0.0
        assert obj.learning_artifacts_count == 0
        assert obj.learning_hash == ""


class TestCrossCulturalTrustDynamicsDefaults:
    def test_default_values(self) -> None:
        obj = CrossCulturalTrustDynamics()
        assert obj.dynamics_id.startswith(f"{PREFIX}-CT-")
        assert obj.culture_a == ""
        assert obj.culture_b == ""
        assert obj.trust_baseline == 0.0
        assert obj.trust_trajectory == "STABLE"
        assert obj.cultural_compatibility_index == 0.0
        assert obj.conflict_resolution_effectiveness == 0.0
        assert obj.cooperation_frequency == 0.0
        assert obj.dynamics_hash == ""


class TestHumanCivilizationSymbiosisReportDefaults:
    def test_default_values(self) -> None:
        obj = HumanCivilizationSymbiosisReport()
        assert obj.report_id == ""
        assert obj.collaboration is None
        assert obj.global_trust is None
        assert obj.decision_health is None
        assert obj.societal_impact is None
        assert obj.human_sovereignty is None
        assert obj.civilization_learning is None
        assert obj.cross_cultural_trust is None
        assert obj.overall_symbiosis_score == 0.0
        assert obj.summary == ""

    def test_version_field(self) -> None:
        obj = HumanCivilizationSymbiosisReport()
        assert obj.__version__ == "1.0.0"


# ===========================================================================
# 2. Component run(None) tests (7 components)
# ===========================================================================

class TestLargeScaleCollaborationOrchestrator:
    def test_run_none(self) -> None:
        comp = LargeScaleCollaborationOrchestrator()
        result = comp.run(None)
        assert result["collaboration_domain"] == ""
        assert result["human_population_estimate"] == 0
        assert result["ai_agents_count"] == 0
        assert result["collaboration_modality"] == ""
        assert result["synergy_score"] == 0.0
        assert result["human_agency_preservation"] == 0.0
        assert result["collaboration_outcomes"] == []
        assert len(result["collaboration_hash"]) == 64

    def test_run_with_data(self) -> None:
        comp = LargeScaleCollaborationOrchestrator()
        result = comp.run({
            "collaboration_domain": "Education",
            "human_population_estimate": 500000,
            "ai_agents_count": 200,
            "synergy_score": 0.85,
            "human_agency_preservation": 0.92,
        })
        assert result["collaboration_domain"] == "Education"
        assert result["synergy_score"] == 0.85
        assert result["human_agency_preservation"] == 0.92
        assert len(result["collaboration_hash"]) == 64

    def test_clamping_scores(self) -> None:
        comp = LargeScaleCollaborationOrchestrator()
        result = comp.run({"synergy_score": 1.5, "human_agency_preservation": -0.3})
        assert result["synergy_score"] == 1.0
        assert result["human_agency_preservation"] == 0.0

    def test_negative_counts_clamped(self) -> None:
        comp = LargeScaleCollaborationOrchestrator()
        result = comp.run({"human_population_estimate": -10, "ai_agents_count": -5})
        assert result["human_population_estimate"] == 0
        assert result["ai_agents_count"] == 0

    def test_to_schema(self) -> None:
        comp = LargeScaleCollaborationOrchestrator()
        result = comp.run({"synergy_score": 0.5})
        schema = comp.to_schema(result)
        assert isinstance(schema, LargeScaleHumanAICollaboration)
        assert schema.synergy_score == result["synergy_score"]
        assert schema.collaboration_hash == result["collaboration_hash"]

    def test_deterministic_hash(self) -> None:
        comp = LargeScaleCollaborationOrchestrator()
        r1 = comp.run({"collaboration_domain": "Test", "synergy_score": 0.7})
        r2 = comp.run({"collaboration_domain": "Test", "synergy_score": 0.7})
        assert r1["collaboration_hash"] == r2["collaboration_hash"]

    def test_hash_changes_with_data(self) -> None:
        comp = LargeScaleCollaborationOrchestrator()
        r1 = comp.run({"collaboration_domain": "A"})
        r2 = comp.run({"collaboration_domain": "B"})
        assert r1["collaboration_hash"] != r2["collaboration_hash"]


class TestGlobalOperationalTrustModeler:
    def test_run_none(self) -> None:
        comp = GlobalOperationalTrustModeler()
        result = comp.run(None)
        assert result["trust_domain"] == ""
        assert result["population_segment"] == ""
        assert result["trust_index"] == 0.0
        assert result["trust_velocity"] == 0.0
        assert result["trust_volatility"] == 0.0
        assert result["erosion_events_detected"] == 0
        assert result["trust_restoration_capacity"] == 0.0
        assert len(result["trust_hash"]) == 64

    def test_run_with_data(self) -> None:
        comp = GlobalOperationalTrustModeler()
        result = comp.run({
            "trust_domain": "Healthcare AI",
            "trust_index": 0.78,
            "trust_volatility": 0.3,
            "erosion_events_detected": 2,
        })
        assert result["trust_index"] == 0.78
        assert result["erosion_events_detected"] == 2

    def test_clamping_trust_scores(self) -> None:
        comp = GlobalOperationalTrustModeler()
        result = comp.run({"trust_index": 2.0, "trust_volatility": -0.5, "trust_restoration_capacity": 1.5})
        assert result["trust_index"] == 1.0
        assert result["trust_volatility"] == 0.0
        assert result["trust_restoration_capacity"] == 1.0

    def test_to_schema(self) -> None:
        comp = GlobalOperationalTrustModeler()
        result = comp.run({"trust_index": 0.6})
        schema = comp.to_schema(result)
        assert isinstance(schema, GlobalOperationalTrustModel)
        assert schema.trust_index == 0.6


class TestCognitiveLoadDecisionHealthMonitor:
    def test_run_none(self) -> None:
        comp = CognitiveLoadDecisionHealthMonitor()
        result = comp.run(None)
        assert result["decision_maker_role"] == ""
        assert result["cognitive_load_index"] == 0.0
        assert result["decision_quality_score"] == 0.0
        assert result["fatigue_indicators"] == []
        assert result["intervention_recommended"] is False
        assert result["decision_latency_ms"] == 0
        assert result["error_rate"] == 0.0
        assert len(result["health_hash"]) == 64

    def test_run_with_data(self) -> None:
        comp = CognitiveLoadDecisionHealthMonitor()
        result = comp.run({
            "decision_maker_role": "Radiologist",
            "cognitive_load_index": 0.75,
            "decision_quality_score": 0.82,
            "intervention_recommended": True,
            "decision_latency_ms": 350,
        })
        assert result["decision_maker_role"] == "Radiologist"
        assert result["cognitive_load_index"] == 0.75
        assert result["intervention_recommended"] is True

    def test_clamping(self) -> None:
        comp = CognitiveLoadDecisionHealthMonitor()
        result = comp.run({
            "cognitive_load_index": 1.5,
            "decision_quality_score": -0.3,
            "error_rate": 2.0,
            "decision_latency_ms": -100,
        })
        assert result["cognitive_load_index"] == 1.0
        assert result["decision_quality_score"] == 0.0
        assert result["error_rate"] == 1.0
        assert result["decision_latency_ms"] == 0

    def test_to_schema(self) -> None:
        comp = CognitiveLoadDecisionHealthMonitor()
        result = comp.run({"decision_quality_score": 0.5})
        schema = comp.to_schema(result)
        assert isinstance(schema, CognitiveLoadDecisionHealth)
        assert schema.decision_quality_score == 0.5


class TestAISocietalImpactGovernanceEngine:
    def test_run_none(self) -> None:
        comp = AISocietalImpactGovernanceEngine()
        result = comp.run(None)
        assert result["impact_domain"] == ""
        assert result["affected_population_segments"] == []
        assert result["positive_impact_score"] == 0.0
        assert result["negative_impact_score"] == 0.0
        assert result["mitigation_strategies"] == []
        assert result["stakeholder_consensus_level"] == 0.0
        assert result["regulatory_compliance_score"] == 0.0
        assert len(result["governance_hash"]) == 64

    def test_run_with_data(self) -> None:
        comp = AISocietalImpactGovernanceEngine()
        result = comp.run({
            "impact_domain": "Employment",
            "positive_impact_score": 0.65,
            "negative_impact_score": 0.35,
            "regulatory_compliance_score": 0.88,
        })
        assert result["impact_domain"] == "Employment"
        assert result["positive_impact_score"] == 0.65

    def test_clamping(self) -> None:
        comp = AISocietalImpactGovernanceEngine()
        result = comp.run({
            "positive_impact_score": 2.0,
            "stakeholder_consensus_level": -1.0,
            "regulatory_compliance_score": 5.0,
        })
        assert result["positive_impact_score"] == 1.0
        assert result["stakeholder_consensus_level"] == 0.0
        assert result["regulatory_compliance_score"] == 1.0

    def test_to_schema(self) -> None:
        comp = AISocietalImpactGovernanceEngine()
        result = comp.run({"positive_impact_score": 0.4})
        schema = comp.to_schema(result)
        assert isinstance(schema, AISocietalImpactGovernance)
        assert schema.positive_impact_score == 0.4


class TestHumanSovereigntyReinforcementEngine:
    def test_run_none(self) -> None:
        comp = HumanSovereigntyReinforcementEngine()
        result = comp.run(None)
        assert result["sovereignty_domain"] == ""
        assert result["human_override_mechanisms"] == []
        assert result["override_success_rate"] == 0.0
        assert result["ai_decision_reversal_count"] == 0
        assert result["human_decision_primacy_index"] == 0.0
        assert result["sovereign_gate_count"] == 0
        assert result["reinforcement_effectiveness"] == 0.0
        assert len(result["sovereignty_hash"]) == 64

    def test_run_with_data(self) -> None:
        comp = HumanSovereigntyReinforcementEngine()
        result = comp.run({
            "sovereignty_domain": "Military",
            "override_success_rate": 0.95,
            "ai_decision_reversal_count": 12,
            "human_decision_primacy_index": 0.88,
        })
        assert result["sovereignty_domain"] == "Military"
        assert result["ai_decision_reversal_count"] == 12

    def test_clamping(self) -> None:
        comp = HumanSovereigntyReinforcementEngine()
        result = comp.run({
            "override_success_rate": 1.5,
            "human_decision_primacy_index": -0.2,
            "reinforcement_effectiveness": 3.0,
            "ai_decision_reversal_count": -5,
        })
        assert result["override_success_rate"] == 1.0
        assert result["human_decision_primacy_index"] == 0.0
        assert result["reinforcement_effectiveness"] == 1.0
        assert result["ai_decision_reversal_count"] == 0

    def test_to_schema(self) -> None:
        comp = HumanSovereigntyReinforcementEngine()
        result = comp.run({"human_decision_primacy_index": 0.7})
        schema = comp.to_schema(result)
        assert isinstance(schema, HumanSovereigntyReinforcement)
        assert schema.human_decision_primacy_index == 0.7


class TestCivilizationScaleCoLearningEngine:
    def test_run_none(self) -> None:
        comp = CivilizationScaleCoLearningEngine()
        result = comp.run(None)
        assert result["learning_domain"] == ""
        assert result["participating_population"] == 0
        assert result["knowledge_retention_rate"] == 0.0
        assert result["skill_transfer_effectiveness"] == 0.0
        assert result["cross_generational_transfer"] == 0.0
        assert result["collective_intelligence_gain"] == 0.0
        assert result["learning_artifacts_count"] == 0
        assert len(result["learning_hash"]) == 64

    def test_run_with_data(self) -> None:
        comp = CivilizationScaleCoLearningEngine()
        result = comp.run({
            "learning_domain": "Mathematics",
            "participating_population": 10000,
            "knowledge_retention_rate": 0.91,
            "collective_intelligence_gain": 0.73,
        })
        assert result["learning_domain"] == "Mathematics"
        assert result["participating_population"] == 10000

    def test_clamping(self) -> None:
        comp = CivilizationScaleCoLearningEngine()
        result = comp.run({
            "knowledge_retention_rate": 1.5,
            "collective_intelligence_gain": -0.5,
            "participating_population": -100,
        })
        assert result["knowledge_retention_rate"] == 1.0
        assert result["collective_intelligence_gain"] == 0.0
        assert result["participating_population"] == 0

    def test_to_schema(self) -> None:
        comp = CivilizationScaleCoLearningEngine()
        result = comp.run({"collective_intelligence_gain": 0.55})
        schema = comp.to_schema(result)
        assert isinstance(schema, CivilizationScaleCoLearning)
        assert schema.collective_intelligence_gain == 0.55


class TestCrossCulturalTrustDynamicsModeler:
    def test_run_none(self) -> None:
        comp = CrossCulturalTrustDynamicsModeler()
        result = comp.run(None)
        assert result["culture_a"] == ""
        assert result["culture_b"] == ""
        assert result["trust_baseline"] == 0.0
        assert result["trust_trajectory"] == "STABLE"
        assert result["cultural_compatibility_index"] == 0.0
        assert result["conflict_resolution_effectiveness"] == 0.0
        assert result["cooperation_frequency"] == 0.0
        assert len(result["dynamics_hash"]) == 64

    def test_run_with_data(self) -> None:
        comp = CrossCulturalTrustDynamicsModeler()
        result = comp.run({
            "culture_a": "Western",
            "culture_b": "East Asian",
            "trust_baseline": 0.62,
            "trust_trajectory": "IMPROVING",
            "cooperation_frequency": 0.75,
        })
        assert result["culture_a"] == "Western"
        assert result["culture_b"] == "East Asian"
        assert result["trust_trajectory"] == "IMPROVING"

    def test_invalid_trajectory_defaults_to_stable(self) -> None:
        comp = CrossCulturalTrustDynamicsModeler()
        result = comp.run({"trust_trajectory": "RANDOM"})
        assert result["trust_trajectory"] == "STABLE"

    def test_clamping(self) -> None:
        comp = CrossCulturalTrustDynamicsModeler()
        result = comp.run({
            "trust_baseline": 2.0,
            "cultural_compatibility_index": -0.3,
            "cooperation_frequency": 1.5,
        })
        assert result["trust_baseline"] == 1.0
        assert result["cultural_compatibility_index"] == 0.0
        assert result["cooperation_frequency"] == 1.0

    def test_to_schema(self) -> None:
        comp = CrossCulturalTrustDynamicsModeler()
        result = comp.run({"trust_baseline": 0.45, "trust_trajectory": "DECLINING"})
        schema = comp.to_schema(result)
        assert isinstance(schema, CrossCulturalTrustDynamics)
        assert schema.trust_baseline == 0.45
        assert schema.trust_trajectory == "DECLINING"


# ===========================================================================
# 3. Engine integration tests
# ===========================================================================

class TestHumanCivilizationSymbiosisEngine:
    def setup_method(self) -> None:
        HumanCivilizationSymbiosisEngine.reset_instance()

    def teardown_method(self) -> None:
        HumanCivilizationSymbiosisEngine.reset_instance()

    def test_singleton(self) -> None:
        e1 = HumanCivilizationSymbiosisEngine.get_instance()
        e2 = HumanCivilizationSymbiosisEngine.get_instance()
        assert e1 is e2

    def test_singleton_reset(self) -> None:
        e1 = HumanCivilizationSymbiosisEngine.get_instance()
        HumanCivilizationSymbiosisEngine.reset_instance()
        e2 = HumanCivilizationSymbiosisEngine.get_instance()
        assert e1 is not e2

    def test_assess_none_data(self) -> None:
        engine = HumanCivilizationSymbiosisEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, HumanCivilizationSymbiosisReport)
        assert report.collaboration is not None
        assert report.global_trust is not None
        assert report.decision_health is not None
        assert report.societal_impact is not None
        assert report.human_sovereignty is not None
        assert report.civilization_learning is not None
        assert report.cross_cultural_trust is not None
        assert report.overall_symbiosis_score == 0.0
        assert len(report.summary) > 0

    def test_assess_empty_dict(self) -> None:
        engine = HumanCivilizationSymbiosisEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, HumanCivilizationSymbiosisReport)
        assert report.collaboration is not None

    def test_assess_full_data(self) -> None:
        engine = HumanCivilizationSymbiosisEngine.get_instance()
        data = {
            "collaboration_data": {
                "collaboration_domain": "Healthcare",
                "synergy_score": 0.85,
                "human_agency_preservation": 0.92,
            },
            "global_trust_data": {
                "trust_domain": "AI Governance",
                "trust_index": 0.78,
            },
            "decision_health_data": {
                "decision_maker_role": "Physician",
                "decision_quality_score": 0.82,
            },
            "societal_impact_data": {
                "impact_domain": "Public Health",
                "positive_impact_score": 0.75,
            },
            "human_sovereignty_data": {
                "sovereignty_domain": "Medical Decisions",
                "human_decision_primacy_index": 0.95,
            },
            "civilization_learning_data": {
                "learning_domain": "Medical Research",
                "collective_intelligence_gain": 0.68,
            },
            "cross_cultural_trust_data": {
                "culture_a": "Western",
                "culture_b": "Eastern",
                "trust_baseline": 0.60,
            },
        }
        report = engine.assess(data)
        assert report.collaboration.synergy_score == 0.85
        assert report.global_trust.trust_index == 0.78
        assert report.decision_health.decision_quality_score == 0.82
        assert report.societal_impact.positive_impact_score == 0.75
        assert report.human_sovereignty.human_decision_primacy_index == 0.95
        assert report.civilization_learning.collective_intelligence_gain == 0.68
        assert report.cross_cultural_trust.trust_baseline == 0.60
        # overall score should be the mean of all 7 component scores
        expected_mean = round(
            (0.85 + 0.78 + 0.82 + 0.75 + 0.95 + 0.68 + 0.60) / 7, 4
        )
        assert report.overall_symbiosis_score == expected_mean
        assert len(report.summary) > 0

    def test_report_id_format(self) -> None:
        engine = HumanCivilizationSymbiosisEngine.get_instance()
        report = engine.assess({})
        assert report.report_id.startswith(f"{PREFIX}-")
        assert len(report.report_id) > 10

    def test_overall_score_calculation(self) -> None:
        engine = HumanCivilizationSymbiosisEngine.get_instance()
        data = {
            "collaboration_data": {"synergy_score": 0.5},
            "global_trust_data": {"trust_index": 0.5},
            "decision_health_data": {"decision_quality_score": 0.5},
            "societal_impact_data": {"positive_impact_score": 0.5},
            "human_sovereignty_data": {"human_decision_primacy_index": 0.5},
            "civilization_learning_data": {"collective_intelligence_gain": 0.5},
            "cross_cultural_trust_data": {"trust_baseline": 0.5},
        }
        report = engine.assess(data)
        assert report.overall_symbiosis_score == 0.5


# ===========================================================================
# 4. Reporter tests
# ===========================================================================

class TestHumanCivilizationSymbiosisReporter:
    def setup_method(self) -> None:
        HumanCivilizationSymbiosisEngine.reset_instance()
        self.engine = HumanCivilizationSymbiosisEngine.get_instance()
        self.report = self.engine.assess({
            "collaboration_data": {
                "collaboration_domain": "Healthcare",
                "synergy_score": 0.85,
                "human_agency_preservation": 0.92,
                "collaboration_outcomes": ["Outcome A", "Outcome B"],
            },
            "global_trust_data": {
                "trust_domain": "AI Governance",
                "trust_index": 0.78,
            },
            "decision_health_data": {
                "decision_maker_role": "Physician",
                "decision_quality_score": 0.82,
            },
            "societal_impact_data": {
                "impact_domain": "Public Health",
                "positive_impact_score": 0.75,
            },
            "human_sovereignty_data": {
                "sovereignty_domain": "Medical",
                "human_decision_primacy_index": 0.95,
            },
            "civilization_learning_data": {
                "learning_domain": "Research",
                "collective_intelligence_gain": 0.68,
            },
            "cross_cultural_trust_data": {
                "culture_a": "Western",
                "culture_b": "Eastern",
                "trust_baseline": 0.60,
            },
        })

    def teardown_method(self) -> None:
        HumanCivilizationSymbiosisEngine.reset_instance()

    def test_export_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanCivilizationSymbiosisReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report, "test_report.json")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["overall_symbiosis_score"] == self.report.overall_symbiosis_score
            assert data["report_id"] == self.report.report_id

    def test_export_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanCivilizationSymbiosisReporter(output_dir=tmpdir)
            path = reporter.export_markdown(self.report, "test_report.md")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "# Human Civilization Symbiosis Report" in content
            assert self.report.report_id in content
            assert str(self.report.overall_symbiosis_score) in content

    def test_export_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanCivilizationSymbiosisReporter(output_dir=tmpdir)
            path = reporter.export_html(self.report, "test_report.html")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert str(self.report.overall_symbiosis_score) in content

    def test_export_grafana(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanCivilizationSymbiosisReporter(output_dir=tmpdir)
            path = reporter.export_grafana(self.report, "test_grafana.json")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
            assert "title" in data["dashboard"]
            assert len(data["dashboard"]["panels"]) >= 1
            panel = data["dashboard"]["panels"][0]
            assert panel["type"] == "gauge"
            assert panel["max"] == 100

    def test_reporter_custom_filename(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanCivilizationSymbiosisReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report, "custom_name.json")
            assert os.path.basename(path) == "custom_name.json"

    def test_export_json_contains_all_sections(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanCivilizationSymbiosisReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report, "full_report.json")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["collaboration"] is not None
            assert data["global_trust"] is not None
            assert data["decision_health"] is not None
            assert data["societal_impact"] is not None
            assert data["human_sovereignty"] is not None
            assert data["civilization_learning"] is not None
            assert data["cross_cultural_trust"] is not None

    def test_default_output_dir(self) -> None:
        reporter = HumanCivilizationSymbiosisReporter()
        assert reporter.output_dir == "operations/reports/output"
