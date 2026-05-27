from __future__ import annotations

from typing import Any

from metacivilization.governance.schemas import CivilizationCoherenceScore


class CivilizationCoherenceScorer:
    """Scores overall civilization coherence across normative, institutional,
    and cultural dimensions.

    The overall_coherence is computed as a weighted average: normative (40%),
    institutional (35%), and cultural (25%), with each dimension scored on a
    0.0-1.0 scale.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def score(self) -> dict[str, Any]:
        normative = self._data.get("normative_coherence", self._default_normative())
        institutional = self._data.get("institutional_coherence", self._default_institutional())
        cultural = self._data.get("cultural_coherence", self._default_cultural())
        overall = self._data.get(
            "overall_coherence",
            self._weighted_average(
                float(normative),
                float(institutional),
                float(cultural),
            ),
        )
        return {
            "normative_coherence": float(normative),
            "institutional_coherence": float(institutional),
            "cultural_coherence": float(cultural),
            "overall_coherence": float(overall),
        }

    def _default_normative(self) -> float:
        return 0.5

    def _default_institutional(self) -> float:
        return 0.5

    def _default_cultural(self) -> float:
        return 0.5

    def _weighted_average(self, normative: float, institutional: float, cultural: float) -> float:
        return min(1.0, normative * 0.40 + institutional * 0.35 + cultural * 0.25)

    def to_schema(self, result: dict[str, Any]) -> CivilizationCoherenceScore:
        return CivilizationCoherenceScore(
            normative_coherence=result["normative_coherence"],
            institutional_coherence=result["institutional_coherence"],
            cultural_coherence=result["cultural_coherence"],
            overall_coherence=result["overall_coherence"],
        )
