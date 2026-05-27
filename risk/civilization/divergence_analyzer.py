"""risk/civilization/divergence_analyzer — regulatory divergence measurement between jurisdictions"""

from __future__ import annotations

import uuid

from risk.civilization.schemas import RegulatoryCivilizationDivergence

PREFIX = "RCV"


class RegulatoryDivergenceAnalyzer:
    """Measures regulatory divergence between two jurisdictions."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        jurisdiction_a = data.get("jurisdiction_a", "")
        jurisdiction_b = data.get("jurisdiction_b", "")
        regulations_a = data.get("regulations_a", [])
        regulations_b = data.get("regulations_b", [])

        # Find divergent regulations (unique to each jurisdiction)
        set_a = set(str(r) for r in regulations_a) if isinstance(regulations_a, list) else set()
        set_b = set(str(r) for r in regulations_b) if isinstance(regulations_b, list) else set()

        divergent = sorted(set_a.symmetric_difference(set_b))
        common = set_a.intersection(set_b)

        # Divergence index: proportion of regulations that differ
        total_unique = len(set_a.union(set_b))
        if total_unique > 0:
            divergence_index = min(100.0, round((len(divergent) / total_unique) * 100.0, 2))
        else:
            divergence_index = 0.0

        # Harmonization feasibility
        total_regs = len(set_a) + len(set_b)
        if total_regs > 0:
            harmonization = max(0.0, min(100.0, round((len(common) / max(len(set_a.union(set_b)), 1)) * 100.0 + 20.0, 2)))
        else:
            harmonization = 100.0

        return {
            "jurisdiction_a": str(jurisdiction_a),
            "jurisdiction_b": str(jurisdiction_b),
            "divergence_index": divergence_index,
            "divergent_regulations": divergent,
            "harmonization_feasibility": harmonization,
        }

    def to_schema(self, result: dict) -> RegulatoryCivilizationDivergence:
        return RegulatoryCivilizationDivergence(
            divergence_id=f"{PREFIX}-RCD-{uuid.uuid4().hex[:8]}",
            jurisdiction_a=result["jurisdiction_a"],
            jurisdiction_b=result["jurisdiction_b"],
            divergence_index=result["divergence_index"],
            divergent_regulations=result["divergent_regulations"],
            harmonization_feasibility=result["harmonization_feasibility"],
        )
