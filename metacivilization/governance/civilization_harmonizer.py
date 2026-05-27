from __future__ import annotations

from typing import Any

from metacivilization.governance.schemas import SovereignCivilizationHarmonization


class SovereignCivilizationHarmonizationEngine:
    """Harmonizes policies across sovereign civilizations.

    Resolves policy conflicts between source civilizations by identifying
    common ground and computing harmonization coherence scores.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def harmonize(self) -> dict[str, Any]:
        sources = self._data.get("source_civilizations", [])
        policies = self._data.get(
            "harmonized_policies",
            self._estimate_harmonized_policies(sources),
        )
        conflicts = self._data.get("conflict_resolution_count", len(sources) * 2 if sources else 0)
        coherence = self._data.get(
            "harmonization_coherence",
            self._compute_coherence(sources, int(policies), int(conflicts)),
        )
        return {
            "source_civilizations": sources,
            "harmonized_policies": int(policies),
            "conflict_resolution_count": int(conflicts),
            "harmonization_coherence": float(coherence),
        }

    def _estimate_harmonized_policies(self, sources: list[str]) -> int:
        if not sources:
            return 0
        return max(1, len(sources) * 3)

    def _compute_coherence(self, sources: list[str], policies: int, conflicts: int) -> float:
        if not sources:
            return 0.0
        base = 0.4
        ratio = policies / max(1.0, float(policies + conflicts))
        return min(1.0, base + ratio * 0.5 + len(sources) * 0.05)

    def to_schema(self, result: dict[str, Any]) -> SovereignCivilizationHarmonization:
        return SovereignCivilizationHarmonization(
            source_civilizations=result["source_civilizations"],
            harmonized_policies=result["harmonized_policies"],
            conflict_resolution_count=result["conflict_resolution_count"],
            harmonization_coherence=result["harmonization_coherence"],
        )
