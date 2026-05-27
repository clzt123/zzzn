"""ConstitutionalSurvivalScorer — multi-factor survival scoring."""
from __future__ import annotations

import hashlib
from typing import Any

from constitutional.evolution.schemas import ConstitutionalSurvivalScore


class ConstitutionalSurvivalScorer:
    """Computes a multi-dimensional survival score for constitutional fitness.

    Factors:
    - Adaptive capacity: how well the constitution adapts to amendments
    - Environmental fit: how well the constitution matches its environment
    - Mutation resilience: ability to absorb mutations without breaking
    """

    def score(self, data: dict[str, Any]) -> dict[str, Any]:
        """Compute a comprehensive survival score.

        Parameters
        ----------
        data : dict
            Expected keys:
            - articles (list[str]) — current constitutional articles
            - amendments (list[str]) — proposed/active amendments
            - mutation_events (list[str]) — recent mutation events
            - environmental_signals (list[str]) — environmental indicators
            - base_scores (dict, optional) — {adaptive_capacity, environmental_fit, mutation_resilience}

        Returns
        -------
        dict[str, Any]
        """
        articles: list[str] = list(data.get("articles", []))
        amendments: list[str] = list(data.get("amendments", []))
        mutation_events: list[str] = list(data.get("mutation_events", []))
        environmental_signals: list[str] = list(data.get("environmental_signals", []))
        base_scores: dict[str, float] = dict(data.get("base_scores", {}))

        # Adaptive capacity: ratio of amendments successfully integrated
        adaptive_capacity: float = base_scores.get("adaptive_capacity", 0.5)
        if articles:
            adaptive_capacity = round(
                min(1.0, len(amendments) / max(len(articles), 1) + 0.3), 4
            )

        # Environmental fit: based on environmental signal diversity
        environmental_fit: float = base_scores.get("environmental_fit", 0.5)
        if environmental_signals:
            unique_signals = len(set(environmental_signals))
            environmental_fit = round(
                min(1.0, unique_signals / max(len(environmental_signals), 1) + 0.4), 4
            )

        # Mutation resilience: how many mutations are absorbed
        mutation_resilience: float = base_scores.get("mutation_resilience", 0.5)
        if mutation_events:
            mutation_resilience = round(
                min(1.0, 1.0 - (len(mutation_events) * 0.05)), 4
            )
        mutation_resilience = max(0.1, mutation_resilience)

        # Overall survival score: weighted average
        overall_survival_score: float = round(
            (adaptive_capacity * 0.4)
            + (environmental_fit * 0.3)
            + (mutation_resilience * 0.3),
            4,
        )

        # Identity hash for this survival scoring event
        content = (
            str(articles)
            + str(amendments)
            + str(mutation_events)
            + str(environmental_signals)
        )
        identity_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

        result = {
            "survival_id": data.get("survival_id", ""),
            "adaptive_capacity": adaptive_capacity,
            "environmental_fit": environmental_fit,
            "mutation_resilience": mutation_resilience,
            "overall_survival_score": overall_survival_score,
            "_identity_hash": identity_hash,
        }
        return result

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalSurvivalScore:
        """Convert a result dict into a ConstitutionalSurvivalScore model."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return ConstitutionalSurvivalScore(**schema_data)
