"""Intelligence Ecosystem Engine — singleton orchestrator for all ecosystem components."""

from __future__ import annotations

import hashlib
import threading
import uuid
from datetime import datetime
from typing import Any

from .adaptive_evolution import AdaptiveIntelligenceEvolutionEngine
from .civilization_coordination import CivilizationCoordinationEngine
from .cross_enterprise import CrossEnterpriseCognitionEngine
from .ecosystem_entropy import EcosystemEntropyMonitor
from .ecosystem_equilibrium import EcosystemEquilibriumAnalyzer
from .federated_ecology import FederatedIntelligenceEcologyAnalyzer
from .knowledge_biodiversity import KnowledgeBiodiversityAnalyzer
from .schemas import IntelligenceEcosystemReport


class IntelligenceEcosystemEngine:
    """Singleton engine that composes all 7 intelligence ecosystem components.

    Uses double-checked locking for thread-safe singleton instantiation.
    """

    _instance: IntelligenceEcosystemEngine | None = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> IntelligenceEcosystemEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialized = False
                    cls._instance = instance
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._federated_ecology = FederatedIntelligenceEcologyAnalyzer()
        self._cross_enterprise = CrossEnterpriseCognitionEngine()
        self._adaptive_evolution = AdaptiveIntelligenceEvolutionEngine()
        self._ecosystem_equilibrium = EcosystemEquilibriumAnalyzer()
        self._knowledge_biodiversity = KnowledgeBiodiversityAnalyzer()
        self._ecosystem_entropy = EcosystemEntropyMonitor()
        self._civilization_coordination = CivilizationCoordinationEngine()
        self._initialized = True

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (mainly for testing)."""
        with cls._lock:
            cls._instance = None

    def _generate_report_id(self) -> str:
        """Generate a report ID in the format IEC-YYYYMMDD-HHMMSS-xxxxxxxx."""
        now = datetime.utcnow()
        timestamp = now.strftime("%Y%m%d-%H%M%S")
        suffix = uuid.uuid4().hex[:8]
        return f"IEC-{timestamp}-{suffix}"

    def assess(self, data: dict[str, Any] | None = None) -> IntelligenceEcosystemReport:
        """Assess the full intelligence ecosystem and produce a report.

        Args:
            data: Optional dictionary with keys matching the seven components:
                  ecology_data, cross_enterprise_data, evolution_data,
                  equilibrium_data, biodiversity_data, entropy_data,
                  coordination_data.

        Returns:
            An IntelligenceEcosystemReport aggregating all component results.
        """
        if data is None:
            data = {}

        # Extract per-component data
        ecology_data = data.get("ecology_data", {})
        cross_enterprise_data = data.get("cross_enterprise_data", {})
        evolution_data = data.get("evolution_data", {})
        equilibrium_data = data.get("equilibrium_data", {})
        biodiversity_data = data.get("biodiversity_data", {})
        entropy_data = data.get("entropy_data", {})
        coordination_data = data.get("coordination_data", {})

        # Analyze via each component
        ecology_result = self._federated_ecology.analyze(ecology_data)
        ecology_schema = self._federated_ecology.to_schema(ecology_result)

        cross_enterprise_result = self._cross_enterprise.exchange(cross_enterprise_data)
        cross_enterprise_cognitions = [
            self._cross_enterprise.to_schema(cross_enterprise_result)
        ]

        evolution_result = self._adaptive_evolution.evolve(evolution_data)
        evolutions = [self._adaptive_evolution.to_schema(evolution_result)]

        equilibrium_result = self._ecosystem_equilibrium.analyze(equilibrium_data)
        equilibria = [self._ecosystem_equilibrium.to_schema(equilibrium_result)]

        biodiversity_result = self._knowledge_biodiversity.analyze(biodiversity_data)
        biodiversities = [self._knowledge_biodiversity.to_schema(biodiversity_result)]

        entropy_result = self._ecosystem_entropy.monitor(entropy_data)
        entropies = [self._ecosystem_entropy.to_schema(entropy_result)]

        coordination_result = self._civilization_coordination.coordinate(coordination_data)
        coordinations = [self._civilization_coordination.to_schema(coordination_result)]

        # Compute overall ecosystem score
        scores = [
            ecology_schema.ecological_health,
            cross_enterprise_cognitions[0].propagation_trust_score,
            evolutions[0].fitness_score,
            equilibria[0].stability_margin,
            biodiversities[0].biodiversity_index,
            1.0 - entropies[0].entropy_level,
            coordinations[0].coordination_health,
        ]
        overall_ecosystem_score = round(sum(scores) / len(scores), 4)

        # Build summary
        summary_parts = [
            f"Ecosystem health: {ecology_schema.ecological_health:.2f}",
            f"Trust score: {cross_enterprise_cognitions[0].propagation_trust_score:.2f}",
            f"Fitness: {evolutions[0].fitness_score:.2f}",
            f"Stability: {equilibria[0].stability_margin:.2f}",
            f"Biodiversity: {biodiversities[0].biodiversity_index:.2f}",
            f"Entropy: {entropies[0].entropy_level:.2f} ({entropies[0].entropy_trend})",
            f"Coordination health: {coordinations[0].coordination_health:.2f}",
        ]
        summary = " | ".join(summary_parts)

        return IntelligenceEcosystemReport(
            report_id=self._generate_report_id(),
            generated_at=datetime.utcnow(),
            ecology=ecology_schema,
            cross_enterprise_cognitions=cross_enterprise_cognitions,
            evolutions=evolutions,
            equilibria=equilibria,
            biodiversities=biodiversities,
            entropies=entropies,
            coordinations=coordinations,
            overall_ecosystem_score=overall_ecosystem_score,
            summary=summary,
        )
