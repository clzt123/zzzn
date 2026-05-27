"""Meta Ecosystem Engine — singleton orchestrator for all meta ecosystem components."""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any

from .adaptive_transcendence import AdaptiveEcosystemTranscendenceEngine
from .biodiversity_preservation import IntelligenceBiodiversityPreservationEngine
from .entropy_resistance import EntropyResistantCoordinationEngine
from .meta_intelligence import MetaIntelligenceEcosystemAnalyzer
from .multi_continuum_balancing import MultiContinuumCognitionBalancingEngine
from .resilience_propagation import ResilientEcosystemPropagationEngine
from .schemas import MetaEcosystemReport
from .supra_cognition import SupraCivilizationCognitionExchangeEngine

PREFIX = "IME"


class MetaEcosystemEngine:
    """Singleton engine that composes all 7 meta ecosystem components.

    Uses double-checked locking for thread-safe singleton instantiation.
    """

    _instance: MetaEcosystemEngine | None = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> MetaEcosystemEngine:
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
        self._meta_intelligence = MetaIntelligenceEcosystemAnalyzer()
        self._supra_cognition = SupraCivilizationCognitionExchangeEngine()
        self._adaptive_transcendence = AdaptiveEcosystemTranscendenceEngine()
        self._entropy_resistance = EntropyResistantCoordinationEngine()
        self._biodiversity_preservation = IntelligenceBiodiversityPreservationEngine()
        self._continuum_balancing = MultiContinuumCognitionBalancingEngine()
        self._resilience_propagation = ResilientEcosystemPropagationEngine()
        self._initialized = True

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (mainly for testing)."""
        with cls._lock:
            cls._instance = None

    def _generate_report_id(self) -> str:
        """Generate a report ID in the format IME-YYYYMMDD-HHMMSS-xxxxxxxx."""
        now = datetime.utcnow()
        timestamp = now.strftime("%Y%m%d-%H%M%S")
        suffix = uuid.uuid4().hex[:8]
        return f"{PREFIX}-{timestamp}-{suffix}"

    def assess(self, data: dict[str, Any] | None = None) -> MetaEcosystemReport:
        """Assess the full meta ecosystem and produce a report.

        Args:
            data: Optional dictionary with keys matching the seven components:
                  meta_intelligence_data, supra_cognition_data, adaptive_transcendence_data,
                  entropy_resistance_data, biodiversity_preservation_data,
                  continuum_balancing_data, resilience_propagation_data.

        Returns:
            A MetaEcosystemReport aggregating all component results.
        """
        if data is None:
            data = {}

        # Extract per-component data
        meta_intelligence_data = data.get("meta_intelligence_data", {})
        supra_cognition_data = data.get("supra_cognition_data", {})
        adaptive_transcendence_data = data.get("adaptive_transcendence_data", {})
        entropy_resistance_data = data.get("entropy_resistance_data", {})
        biodiversity_preservation_data = data.get("biodiversity_preservation_data", {})
        continuum_balancing_data = data.get("continuum_balancing_data", {})
        resilience_propagation_data = data.get("resilience_propagation_data", {})

        # Analyze via each component
        meta_intelligence_result = self._meta_intelligence.analyze(meta_intelligence_data)
        meta_intelligence_schema = self._meta_intelligence.to_schema(meta_intelligence_result)

        supra_cognition_result = self._supra_cognition.exchange(supra_cognition_data)
        supra_cognition_schema = self._supra_cognition.to_schema(supra_cognition_result)

        adaptive_transcendence_result = self._adaptive_transcendence.transcend(adaptive_transcendence_data)
        adaptive_transcendence_schema = self._adaptive_transcendence.to_schema(adaptive_transcendence_result)

        entropy_resistance_result = self._entropy_resistance.coordinate(entropy_resistance_data)
        entropy_resistance_schema = self._entropy_resistance.to_schema(entropy_resistance_result)

        biodiversity_preservation_result = self._biodiversity_preservation.preserve(biodiversity_preservation_data)
        biodiversity_preservation_schema = self._biodiversity_preservation.to_schema(biodiversity_preservation_result)

        continuum_balancing_result = self._continuum_balancing.balance(continuum_balancing_data)
        continuum_balancing_schema = self._continuum_balancing.to_schema(continuum_balancing_result)

        resilience_propagation_result = self._resilience_propagation.propagate(resilience_propagation_data)
        resilience_propagation_schema = self._resilience_propagation.to_schema(resilience_propagation_result)

        # Compute overall meta ecosystem score
        scores: list[float] = [
            meta_intelligence_schema.meta_ecosystem_health,
            supra_cognition_schema.exchange_coherence,
            adaptive_transcendence_schema.transcendence_readiness,
            entropy_resistance_schema.coordination_robustness,
            biodiversity_preservation_schema.preservation_effectiveness,
            continuum_balancing_schema.cross_continuum_harmony,
            resilience_propagation_schema.resilience_transfer_rate,
        ]
        overall_meta_ecosystem_score = round(sum(scores) / len(scores), 4)

        # Build summary
        summary_parts = [
            f"Meta health: {meta_intelligence_schema.meta_ecosystem_health:.2f}",
            f"Exchange coherence: {supra_cognition_schema.exchange_coherence:.2f}",
            f"Transcendence readiness: {adaptive_transcendence_schema.transcendence_readiness:.2f}",
            f"Coordination robustness: {entropy_resistance_schema.coordination_robustness:.2f}",
            f"Preservation effectiveness: {biodiversity_preservation_schema.preservation_effectiveness:.2f}",
            f"Continuum harmony: {continuum_balancing_schema.cross_continuum_harmony:.2f}",
            f"Resilience transfer: {resilience_propagation_schema.resilience_transfer_rate:.2f}",
        ]
        summary = " | ".join(summary_parts)

        return MetaEcosystemReport(
            report_id=self._generate_report_id(),
            generated_at=datetime.utcnow(),
            meta_intelligence=meta_intelligence_schema,
            supra_cognition=supra_cognition_schema,
            adaptive_transcendence=adaptive_transcendence_schema,
            entropy_resistance=entropy_resistance_schema,
            biodiversity_preservation=biodiversity_preservation_schema,
            continuum_balancing=continuum_balancing_schema,
            resilience_propagation=resilience_propagation_schema,
            overall_meta_ecosystem_score=overall_meta_ecosystem_score,
            summary=summary,
        )
