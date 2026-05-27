"""HumanCivilizationSymbiosisEngine — singleton orchestrator for human-AI symbiosis assessment."""
from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Optional

from civilization.human_symbiosis.collaboration import LargeScaleCollaborationOrchestrator
from civilization.human_symbiosis.global_trust import GlobalOperationalTrustModeler
from civilization.human_symbiosis.decision_health import CognitiveLoadDecisionHealthMonitor
from civilization.human_symbiosis.societal_impact import AISocietalImpactGovernanceEngine
from civilization.human_symbiosis.human_sovereignty import HumanSovereigntyReinforcementEngine
from civilization.human_symbiosis.civilization_learning import CivilizationScaleCoLearningEngine
from civilization.human_symbiosis.cross_cultural_trust import CrossCulturalTrustDynamicsModeler
from civilization.human_symbiosis.schemas import PREFIX, HumanCivilizationSymbiosisReport


class HumanCivilizationSymbiosisEngine:
    """Singleton engine that composes all 7 human-AI symbiosis components for holistic assessment."""

    _instance: Optional["HumanCivilizationSymbiosisEngine"] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._collaboration = LargeScaleCollaborationOrchestrator()
            self._global_trust = GlobalOperationalTrustModeler()
            self._decision_health = CognitiveLoadDecisionHealthMonitor()
            self._societal_impact = AISocietalImpactGovernanceEngine()
            self._human_sovereignty = HumanSovereigntyReinforcementEngine()
            self._civilization_learning = CivilizationScaleCoLearningEngine()
            self._cross_cultural_trust = CrossCulturalTrustDynamicsModeler()
            self._initialized = True

    @classmethod
    def get_instance(cls) -> "HumanCivilizationSymbiosisEngine":
        """Return the singleton instance with double-checked locking."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (useful for testing)."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> HumanCivilizationSymbiosisReport:
        """Run a full human-AI symbiosis assessment over all 7 dimensions.

        Args:
            data: dict with optional keys:
                collaboration_data, global_trust_data, decision_health_data,
                societal_impact_data, human_sovereignty_data,
                civilization_learning_data, cross_cultural_trust_data

        Returns:
            HumanCivilizationSymbiosisReport with all results and overall score
        """
        if data is None:
            data = {}

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # Run all 7 components
        collaboration_result = self._collaboration.run(data.get("collaboration_data"))
        collaboration = self._collaboration.to_schema(collaboration_result)

        global_trust_result = self._global_trust.run(data.get("global_trust_data"))
        global_trust = self._global_trust.to_schema(global_trust_result)

        decision_health_result = self._decision_health.run(data.get("decision_health_data"))
        decision_health = self._decision_health.to_schema(decision_health_result)

        societal_impact_result = self._societal_impact.run(data.get("societal_impact_data"))
        societal_impact = self._societal_impact.to_schema(societal_impact_result)

        human_sovereignty_result = self._human_sovereignty.run(data.get("human_sovereignty_data"))
        human_sovereignty = self._human_sovereignty.to_schema(human_sovereignty_result)

        civilization_learning_result = self._civilization_learning.run(data.get("civilization_learning_data"))
        civilization_learning = self._civilization_learning.to_schema(civilization_learning_result)

        cross_cultural_trust_result = self._cross_cultural_trust.run(data.get("cross_cultural_trust_data"))
        cross_cultural_trust = self._cross_cultural_trust.to_schema(cross_cultural_trust_result)

        # Compute overall symbiosis score as mean of 7 component scores
        scores = [
            collaboration.synergy_score,
            global_trust.trust_index,
            decision_health.decision_quality_score,
            societal_impact.positive_impact_score,
            human_sovereignty.human_decision_primacy_index,
            civilization_learning.collective_intelligence_gain,
            cross_cultural_trust.trust_baseline,
        ]
        overall_symbiosis_score = round(sum(scores) / len(scores), 4)

        # Build summary
        summary_parts = [
            f"Collaboration: synergy={collaboration.synergy_score:.4f} agency={collaboration.human_agency_preservation:.4f}",
            f"Global Trust: index={global_trust.trust_index:.4f} volatility={global_trust.trust_volatility:.4f}",
            f"Decision Health: quality={decision_health.decision_quality_score:.4f} error={decision_health.error_rate:.4f}",
            f"Societal Impact: positive={societal_impact.positive_impact_score:.4f} compliance={societal_impact.regulatory_compliance_score:.4f}",
            f"Human Sovereignty: primacy={human_sovereignty.human_decision_primacy_index:.4f} effectiveness={human_sovereignty.reinforcement_effectiveness:.4f}",
            f"Civilization Learning: intelligence={civilization_learning.collective_intelligence_gain:.4f} retention={civilization_learning.knowledge_retention_rate:.4f}",
            f"Cross-Cultural Trust: baseline={cross_cultural_trust.trust_baseline:.4f} trajectory={cross_cultural_trust.trust_trajectory}",
        ]
        summary = " | ".join(summary_parts)

        return HumanCivilizationSymbiosisReport(
            report_id=report_id,
            collaboration=collaboration,
            global_trust=global_trust,
            decision_health=decision_health,
            societal_impact=societal_impact,
            human_sovereignty=human_sovereignty,
            civilization_learning=civilization_learning,
            cross_cultural_trust=cross_cultural_trust,
            overall_symbiosis_score=overall_symbiosis_score,
            summary=summary,
        )
