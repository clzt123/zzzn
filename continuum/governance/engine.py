"""continuum/governance/engine.py — Singleton ContinumGovernanceEngine composing all 7 governance components."""

from __future__ import annotations

import threading
from typing import Any

from continuum.governance.schemas import (
    PREFIX,
    ContinuumGovernanceReport,
)
from continuum.governance.inter_civilization import InterCivilizationGovernanceEngine
from continuum.governance.treaty_federation import AutonomousTreatyFederationEngine
from continuum.governance.continuity_enforcement import (
    SovereignContinuityEnforcementEngine,
)
from continuum.governance.governance_immortality import GovernanceImmortalityModelEngine
from continuum.governance.constitutional_continuity import ConstitutionalContinuityEngine
from continuum.governance.continuity_scorer import CivilizationContinuityScorer
from continuum.governance.continuity_ledger import ImmutableContinuityLedgerEngine


class ContinuumGovernanceEngine:
    """Singleton engine that composes all seven governance components to produce a complete continuum governance report."""

    _instance: ContinuumGovernanceEngine | None = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> ContinuumGovernanceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True

    @classmethod
    def get_instance(cls) -> ContinuumGovernanceEngine:
        """Return the singleton instance, creating it if necessary."""
        return cls()

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance for testing or reconfiguration."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> ContinuumGovernanceReport:
        """Compose all 7 components and build a complete ContinuumGovernanceReport."""
        payload: dict[str, Any] = data if data is not None else {}

        inter_data: dict[str, Any] = payload.get("inter_civilization", {})
        treaty_data: dict[str, Any] = payload.get("treaty_federation", {})
        enforcement_data: dict[str, Any] = payload.get("continuity_enforcement", {})
        immortality_data: dict[str, Any] = payload.get("governance_immortality", {})
        constitutional_data: dict[str, Any] = payload.get("constitutional_continuity", {})
        scorer_data: dict[str, Any] = payload.get("continuity_scorer", {})
        ledger_data: dict[str, Any] = payload.get("continuity_ledger", {})

        inter_engine: InterCivilizationGovernanceEngine = InterCivilizationGovernanceEngine(inter_data)
        treaty_engine: AutonomousTreatyFederationEngine = AutonomousTreatyFederationEngine(treaty_data)
        enforcement_engine: SovereignContinuityEnforcementEngine = SovereignContinuityEnforcementEngine(enforcement_data)
        immortality_engine: GovernanceImmortalityModelEngine = GovernanceImmortalityModelEngine(immortality_data)
        constitutional_engine: ConstitutionalContinuityEngine = ConstitutionalContinuityEngine(constitutional_data)
        scorer_engine: CivilizationContinuityScorer = CivilizationContinuityScorer(scorer_data)
        ledger_engine: ImmutableContinuityLedgerEngine = ImmutableContinuityLedgerEngine(ledger_data)

        inter_result: dict[str, Any] = inter_engine.process()
        treaty_result: dict[str, Any] = treaty_engine.process()
        enforcement_result: dict[str, Any] = enforcement_engine.process()
        immortality_result: dict[str, Any] = immortality_engine.process()
        constitutional_result: dict[str, Any] = constitutional_engine.process()
        scorer_result: dict[str, Any] = scorer_engine.process()
        ledger_result: dict[str, Any] = ledger_engine.process()

        inter_schema = inter_engine.to_schema(inter_result)
        treaty_schema = treaty_engine.to_schema(treaty_result)
        enforcement_schema = enforcement_engine.to_schema(enforcement_result)
        immortality_schema = immortality_engine.to_schema(immortality_result)
        constitutional_schema = constitutional_engine.to_schema(constitutional_result)
        scorer_schema = scorer_engine.to_schema(scorer_result)
        ledger_schemas = ledger_engine.to_schema(ledger_result)

        overall_continuum_score: float = round(
            (
                inter_schema.federation_strength * 0.15
                + treaty_schema.federation_cohesion * 0.15
                + enforcement_schema.continuity_integrity * 0.2
                + immortality_schema.succession_readiness * 0.15
                + constitutional_schema.constitutional_stability * 0.15
                + scorer_schema.overall_continuity * 0.2
            ),
            4,
        )

        score_level: str = (
            "exceptional" if overall_continuum_score >= 0.9
            else "strong" if overall_continuum_score >= 0.75
            else "stable" if overall_continuum_score >= 0.6
            else "fragile" if overall_continuum_score >= 0.4
            else "critical"
        )

        civilization_count: int = len(inter_schema.connected_civilizations)
        treaty_count: int = treaty_schema.active_treaties
        summary: str = (
            f"Continuum Governance Assessment: {score_level.upper()} "
            f"(score={overall_continuum_score:.2f}). "
            f"{civilization_count} civilizations connected across {treaty_count} active treaties. "
            f"Continuity integrity at {enforcement_schema.continuity_integrity:.2%}, "
            f"projected survival {immortality_schema.projected_survival_years:.0f} years."
        )

        return ContinuumGovernanceReport(
            inter_governance=inter_schema,
            treaty_federation=treaty_schema,
            continuity_enforcement=enforcement_schema,
            immortality_model=immortality_schema,
            constitutional_continuity=constitutional_schema,
            continuity_score=scorer_schema,
            ledger_records=ledger_schemas,
            overall_continuum_score=overall_continuum_score,
            summary=summary,
        )
