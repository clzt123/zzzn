"""CivilizationGovernanceEngine — singleton orchestrator for governance assessment."""
from __future__ import annotations

import threading
from typing import Optional

from civilization.governance.autonomous_law import AutonomousLawPropagator
from civilization.governance.civilization_ledger import CivilizationLedgerEngine
from civilization.governance.constitution_engine import CivilizationConstitutionEngine
from civilization.governance.ethics_lattice import SovereignEthicsLatticeBuilder
from civilization.governance.inter_region_negotiator import InterRegionNegotiationEngine
from civilization.governance.policy_harmonizer import PolicyHarmonizationEngine
from civilization.governance.schemas import CivilizationGovernanceReport
from civilization.governance.treaty_reasoner import TreatyReasoningEngine


class CivilizationGovernanceEngine:
    """Singleton engine that composes all 7 governance components for holistic assessment."""

    _instance: Optional["CivilizationGovernanceEngine"] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._constitution_engine = CivilizationConstitutionEngine()
            self._ethics_lattice_builder = SovereignEthicsLatticeBuilder()
            self._law_propagator = AutonomousLawPropagator()
            self._treaty_reasoner = TreatyReasoningEngine()
            self._policy_harmonizer = PolicyHarmonizationEngine()
            self._negotiator = InterRegionNegotiationEngine()
            self._ledger_engine = CivilizationLedgerEngine()
            self._initialized = True

    @classmethod
    def get_instance(cls) -> "CivilizationGovernanceEngine":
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

    def assess(self, data: dict) -> CivilizationGovernanceReport:
        """Run a full governance assessment over all 7 data dimensions.

        Args:
            data: dict with optional keys:
                constitution_data, ethics_data, law_data, treaty_data,
                harmonization_data, negotiation_data, ledger_data

        Returns:
            CivilizationGovernanceReport with all results and overall score
        """
        # Constitution
        constitution_result = self._constitution_engine.govern(data.get("constitution_data", {}))
        constitution = self._constitution_engine.to_schema(constitution_result)

        # Ethics Lattice
        ethics_result = self._ethics_lattice_builder.build(data.get("ethics_data", {}))
        ethics_lattice = self._ethics_lattice_builder.to_schema(ethics_result)

        # Autonomous Law
        law_data_list = data.get("law_data", [{}])
        if isinstance(law_data_list, dict):
            law_data_list = [law_data_list]
        autonomous_laws = []
        for law_entry in law_data_list:
            law_result = self._law_propagator.propagate(law_entry)
            autonomous_laws.append(self._law_propagator.to_schema(law_result))

        # Treaty Reasoning
        treaty_data_list = data.get("treaty_data", [{}])
        if isinstance(treaty_data_list, dict):
            treaty_data_list = [treaty_data_list]
        treaties = []
        for treaty_entry in treaty_data_list:
            treaty_result = self._treaty_reasoner.reason(treaty_entry)
            treaties.append(self._treaty_reasoner.to_schema(treaty_result))

        # Policy Harmonization
        harmonization_data_list = data.get("harmonization_data", [{}])
        if isinstance(harmonization_data_list, dict):
            harmonization_data_list = [harmonization_data_list]
        harmonizations = []
        for harm_entry in harmonization_data_list:
            harm_result = self._policy_harmonizer.harmonize(harm_entry)
            harmonizations.append(self._policy_harmonizer.to_schema(harm_result))

        # Inter-Region Negotiation
        negotiation_data_list = data.get("negotiation_data", [{}])
        if isinstance(negotiation_data_list, dict):
            negotiation_data_list = [negotiation_data_list]
        negotiations = []
        for neg_entry in negotiation_data_list:
            neg_result = self._negotiator.negotiate(neg_entry)
            negotiations.append(self._negotiator.to_schema(neg_result))

        # Ledger
        ledger_data_list = data.get("ledger_data", [{}])
        if isinstance(ledger_data_list, dict):
            ledger_data_list = [ledger_data_list]
        ledger_records = []
        for ledger_entry in ledger_data_list:
            ledger_result = self._ledger_engine.record(ledger_entry)
            ledger_records.append(self._ledger_engine.to_schema(ledger_result))

        # Overall civilization score
        scores = []
        scores.append(constitution.stability_score)
        scores.append(ethics_lattice.lattice_stability)
        scores.append(ethics_lattice.ethical_coverage_pct)
        for law in autonomous_laws:
            if law.enforcement_status == "active":
                scores.append(100.0)
            else:
                scores.append(50.0)
        for treaty in treaties:
            scores.append(treaty.agreement_probability)
        for harm in harmonizations:
            scores.append(harm.harmonization_score)
        for neg in negotiations:
            if neg.resolution_status == "resolved":
                scores.append(100.0)
            else:
                scores.append(50.0)
        for record in ledger_records:
            if record.immutable_proof:
                scores.append(90.0)

        overall_score = round(sum(scores) / max(1, len(scores)), 2)

        # Generate summary
        summary_parts = [
            f"Constitution: stability={constitution.stability_score}",
            f"Ethics: coverage={ethics_lattice.ethical_coverage_pct}%",
            f"Laws: {len(autonomous_laws)} propagated",
            f"Treaties: {len(treaties)} reasoned",
            f"Harmonizations: {len(harmonizations)} resolved",
            f"Negotiations: {len(negotiations)} concluded",
            f"Ledger: {len(ledger_records)} records",
        ]
        summary = " | ".join(summary_parts)

        return CivilizationGovernanceReport(
            constitution=constitution,
            ethics_lattice=ethics_lattice,
            autonomous_laws=autonomous_laws,
            treaties=treaties,
            harmonizations=harmonizations,
            negotiations=negotiations,
            ledger_records=ledger_records,
            overall_civilization_score=overall_score,
            summary=summary,
        )
