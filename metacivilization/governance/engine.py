from __future__ import annotations

import threading
from datetime import datetime
from typing import Any

from metacivilization.governance.schemas import (
    AutonomousGovernanceTranscendence,
    CivilizationCoherenceScore,
    ContinuityPreservingGovernanceInheritance,
    ImmutableMetaGovernanceLedger,
    MetaCivilizationGovernanceReport,
    MetaGovernanceLattice,
    SovereignCivilizationHarmonization,
    TranscendentTreatyOrchestration,
)
from metacivilization.governance.meta_governance_lattice import MetaGovernanceLatticeBuilder
from metacivilization.governance.transcendent_treaty import TranscendentTreatyOrchestrationEngine
from metacivilization.governance.civilization_harmonizer import SovereignCivilizationHarmonizationEngine
from metacivilization.governance.governance_inheritance import ContinuityPreservingGovernanceInheritanceEngine
from metacivilization.governance.governance_transcendence import AutonomousGovernanceTranscendenceEngine
from metacivilization.governance.meta_ledger import ImmutableMetaGovernanceLedgerEngine
from metacivilization.governance.coherence_scorer import CivilizationCoherenceScorer

PREFIX: str = "MCG"


class MetaCivilizationGovernanceEngine:
    """Singleton engine composing all 7 governance components.

    Performs a full meta-civilization governance assessment and produces a
    comprehensive MetaCivilizationGovernanceReport with overall meta-score.
    """

    _instance: MetaCivilizationGovernanceEngine | None = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> MetaCivilizationGovernanceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    cls._instance = instance
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._lattice_builder = MetaGovernanceLatticeBuilder()
            self._treaty_engine = TranscendentTreatyOrchestrationEngine()
            self._harmonizer_engine = SovereignCivilizationHarmonizationEngine()
            self._inheritance_engine = ContinuityPreservingGovernanceInheritanceEngine()
            self._transcendence_engine = AutonomousGovernanceTranscendenceEngine()
            self._ledger_engine = ImmutableMetaGovernanceLedgerEngine()
            self._coherence_scorer = CivilizationCoherenceScorer()
            self._initialized = True

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance. Useful for testing."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> MetaCivilizationGovernanceReport:
        payload = data or {}

        # 1. Meta-Governance Lattice
        lattice_engine = MetaGovernanceLatticeBuilder(payload.get("lattice", {}))
        lattice_result = lattice_engine.build()
        lattice = lattice_engine.to_schema(lattice_result)

        # 2. Transcendent Treaty
        treaty_engine = TranscendentTreatyOrchestrationEngine(payload.get("treaty", {}))
        treaty_result = treaty_engine.orchestrate()
        treaty = treaty_engine.to_schema(treaty_result)

        # 3. Civilization Harmonization
        harmonizer_engine = SovereignCivilizationHarmonizationEngine(payload.get("harmonization", {}))
        harmonization_result = harmonizer_engine.harmonize()
        harmonization = harmonizer_engine.to_schema(harmonization_result)

        # 4. Governance Inheritance
        inheritance_engine = ContinuityPreservingGovernanceInheritanceEngine(payload.get("inheritance", {}))
        inheritance_result = inheritance_engine.inherit()
        inheritance = inheritance_engine.to_schema(inheritance_result)

        # 5. Governance Transcendence
        transcendence_engine = AutonomousGovernanceTranscendenceEngine(payload.get("transcendence", {}))
        transcendence_result = transcendence_engine.transcend()
        transcendence = transcendence_engine.to_schema(transcendence_result)

        # 6. Meta Ledger
        ledger_engine = ImmutableMetaGovernanceLedgerEngine(payload.get("ledger", {}))
        ledger_result = ledger_engine.record()
        ledger = ledger_engine.to_schema(ledger_result)

        # 7. Coherence Score
        scorer = CivilizationCoherenceScorer(payload.get("coherence", {}))
        score_result = scorer.score()
        coherence = scorer.to_schema(score_result)

        # Compute overall meta-score
        overall = self._compute_overall(
            lattice=lattice,
            treaty=treaty,
            harmonization=harmonization,
            inheritance=inheritance,
            transcendence=transcendence,
            coherence_score=coherence,
        )

        summary = self._generate_summary(overall)

        return MetaCivilizationGovernanceReport(
            generated_at=datetime.utcnow(),
            meta_governance_lattice=lattice,
            transcendent_treaty_orchestration=treaty,
            sovereign_civilization_harmonization=harmonization,
            continuity_preserving_governance_inheritance=inheritance,
            autonomous_governance_transcendence=transcendence,
            immutable_meta_governance_ledger=ledger,
            civilization_coherence_score=coherence,
            overall_meta_score=overall,
            summary=summary,
        )

    def _compute_overall(
        self,
        lattice: MetaGovernanceLattice,
        treaty: TranscendentTreatyOrchestration,
        harmonization: SovereignCivilizationHarmonization,
        inheritance: ContinuityPreservingGovernanceInheritance,
        transcendence: AutonomousGovernanceTranscendence,
        coherence_score: CivilizationCoherenceScore,
    ) -> float:
        components: list[float] = [
            lattice.lattice_stability,
            treaty.treaty_transcendence_score,
            harmonization.harmonization_coherence,
            inheritance.continuity_preservation_pct / 100.0,
            transcendence.transcendence_stability,
            coherence_score.overall_coherence,
        ]
        total = sum(c for c in components)
        return min(1.0, total / float(len(components)))

    def _generate_summary(self, overall: float) -> str:
        if overall >= 0.8:
            return f"Meta-civilization governance is highly coherent and well-structured (score: {overall:.4f})."
        elif overall >= 0.5:
            return f"Meta-civilization governance shows moderate coherence with room for improvement (score: {overall:.4f})."
        else:
            return f"Meta-civilization governance requires significant development to achieve coherence (score: {overall:.4f})."
