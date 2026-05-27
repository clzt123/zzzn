"""SovereignEthicsLatticeBuilder — builds ethical principles lattice."""
from __future__ import annotations

import uuid

from civilization.governance.schemas import PREFIX, SovereignEthicsLattice


class SovereignEthicsLatticeBuilder:
    """Builder for constructing a lattice of ethical principles and conflict-resolution rules."""

    def build(self, data: dict) -> dict:
        """Build an ethics lattice from supplied principles and rules.

        Args:
            data: dict with optional keys: principles, resolution_rules

        Returns:
            dict with built ethics lattice
        """
        principles = data.get("principles", ["Autonomy", "Non-Maleficence", "Beneficence", "Justice"])
        resolution_rules = data.get("resolution_rules", ["Priority: Autonomy > Non-Maleficence when no harm caused"])

        coverage_pct = min(100.0, len(principles) * 25.0)
        stability = max(0.0, 100.0 - len(resolution_rules) * 5.0)
        if not resolution_rules:
            stability = 50.0

        return {
            "ethics_id": f"{PREFIX}-ETHICS-{uuid.uuid4().hex[:8]}",
            "ethical_principles": principles,
            "conflict_resolution_rules": resolution_rules,
            "ethical_coverage_pct": round(coverage_pct, 2),
            "lattice_stability": round(stability, 2),
        }

    def to_schema(self, result: dict) -> SovereignEthicsLattice:
        """Convert built result dictionary to a SovereignEthicsLattice schema object."""
        return SovereignEthicsLattice(
            ethics_id=result.get("ethics_id", f"{PREFIX}-ETHICS-{uuid.uuid4().hex[:8]}"),
            ethical_principles=result.get("ethical_principles", []),
            conflict_resolution_rules=result.get("conflict_resolution_rules", []),
            ethical_coverage_pct=result.get("ethical_coverage_pct", 0.0),
            lattice_stability=result.get("lattice_stability", 0.0),
        )
