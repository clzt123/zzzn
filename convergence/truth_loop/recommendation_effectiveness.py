from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from .schemas import RecommendationEffectiveness


class RecommendationEffectivenessScorer:
    """Scores recommendation effectiveness for the truth loop."""

    def __init__(self) -> None:
        self._recommendations_evaluated: int = 0
        self._effective_recommendations: int = 0
        self._effectiveness_score: float = 0.0
        self._evaluation_hash: str = ""
        self._effectiveness_trend: list[str] = []

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        self._recommendations_evaluated = data.get("recommendations_evaluated", 0)
        self._effective_recommendations = data.get("effective_recommendations", 0)
        self._effectiveness_trend = list(data.get("effectiveness_trend", []))

        if self._recommendations_evaluated > 0:
            self._effectiveness_score = self._effective_recommendations / self._recommendations_evaluated
        else:
            self._effectiveness_score = data.get("effectiveness_score", 0.0)

        raw = f"{self._recommendations_evaluated}:{self._effective_recommendations}:{self._effectiveness_score}:{';'.join(self._effectiveness_trend)}"
        self._evaluation_hash = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "recommendations_evaluated": self._recommendations_evaluated,
            "effective_recommendations": self._effective_recommendations,
            "effectiveness_score": self._effectiveness_score,
            "evaluation_hash": self._evaluation_hash,
            "effectiveness_trend": list(self._effectiveness_trend),
        }

    def to_schema(self, result: dict[str, Any]) -> RecommendationEffectiveness:
        return RecommendationEffectiveness(
            recommendations_evaluated=result.get("recommendations_evaluated", 0),
            effective_recommendations=result.get("effective_recommendations", 0),
            effectiveness_score=result.get("effectiveness_score", 0.0),
            evaluation_hash=result.get("evaluation_hash", ""),
            effectiveness_trend=list(result.get("effectiveness_trend", [])),
        )
