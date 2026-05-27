from __future__ import annotations

import threading
from datetime import datetime
from typing import Any, Optional

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    SupraIntelligenceEcosystemReport,
    SupraIntelligenceOrchestration,
    CollectiveCognitionEquilibrium,
    DistributedIntelligenceMetabolism,
    EcosystemAdaptiveBalancing,
    IntelligenceResiliencePropagation,
    CivilizationCoordinationStability,
    EntropyResistantGovernance,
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


class SupraIntelligenceEcosystemEngine:
    """Singleton engine that orchestrates all Phase 9 components for
    the Autonomous Interstellar Sovereign Intelligence Continuum."""

    _instance: Optional[SupraIntelligenceEcosystemEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        if self._instance is not None:
            raise RuntimeError(
                "Use SupraIntelligenceEcosystemEngine.get_instance() instead"
            )
        self._orchestrator = SupraIntelligenceOrchestrationEngine()
        self._equilibrium = CollectiveCognitionEquilibriumAnalyzer()
        self._metabolism = DistributedIntelligenceMetabolismMonitor()
        self._balancing = EcosystemAdaptiveBalancingEngine()
        self._resilience = IntelligenceResiliencePropagationEngine()
        self._coordination = CivilizationCoordinationStabilityAnalyzer()
        self._entropy = EntropyResistantGovernanceEngine()

    @classmethod
    def get_instance(cls) -> SupraIntelligenceEcosystemEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(
        self,
        data: dict[str, Any] | None = None,
    ) -> SupraIntelligenceEcosystemReport:
        """Run a complete ecosystem assessment across all 7 dimensions."""
        payload = data or {}

        orch_data = payload.get("orchestration", {})
        eq_data = payload.get("equilibrium", {})
        met_data = payload.get("metabolism", {})
        bal_data = payload.get("balancing", {})
        res_data = payload.get("resilience", {})
        coord_data = payload.get("coordination", {})
        ent_data = payload.get("entropy_governance", {})

        self._orchestrator.data = orch_data
        self._equilibrium.data = eq_data
        self._metabolism.data = met_data
        self._balancing.data = bal_data
        self._resilience.data = res_data
        self._coordination.data = coord_data
        self._entropy.data = ent_data

        orch_result = self._orchestrator.process()
        eq_result = self._equilibrium.process()
        met_result = self._metabolism.process()
        bal_result = self._balancing.process()
        res_result = self._resilience.process()
        coord_result = self._coordination.process()
        ent_result = self._entropy.process()

        orch_schema = self._orchestrator.to_schema(orch_result)
        eq_schema = self._equilibrium.to_schema(eq_result)
        met_schema = self._metabolism.to_schema(met_result)
        bal_schema = self._balancing.to_schema(bal_result)
        res_schema = self._resilience.to_schema(res_result)
        coord_schema = self._coordination.to_schema(coord_result)
        ent_schema = self._entropy.to_schema(ent_result)

        # Compute overall ecosystem score
        scores: list[float] = [
            orch_schema.orchestration_health,
            eq_schema.equilibrium_stability,
            met_schema.metabolic_health,
            bal_schema.homeostasis_index,
            res_schema.resilience_transfer_pct,
            coord_schema.stability_margin,
            ent_schema.governance_robustness,
        ]
        overall = round(sum(scores) / len(scores), 4) if scores else 0.0

        # Generate summary
        parts: list[str] = []
        parts.append(f"Orchestration health: {orch_schema.orchestration_health:.1f}%")
        parts.append(f"Equilibrium stability: {eq_schema.equilibrium_stability:.1f}%")
        parts.append(f"Metabolic health: {met_schema.metabolic_health:.1f}%")
        parts.append(f"Homeostasis: {bal_schema.homeostasis_index:.1f}%")
        parts.append(f"Resilience transfer: {res_schema.resilience_transfer_pct:.1f}%")
        parts.append(f"Stability margin: {coord_schema.stability_margin:.1f}%")
        parts.append(f"Governance robustness: {ent_schema.governance_robustness:.1f}%")
        summary = f"SupraIntelligence Ecosystem Score: {overall:.1f}%. " + " | ".join(parts)

        return SupraIntelligenceEcosystemReport(
            orchestration=orch_schema,
            equilibrium=eq_schema,
            metabolism=met_schema,
            balancing=bal_schema,
            resilience=res_schema,
            coordination=coord_schema,
            entropy_governance=ent_schema,
            overall_ecosystem_score=overall,
            summary=summary,
        )
