"""global_score â?global reliability score computation"""

from __future__ import annotations

from operations.reliability.federated.schemas import GlobalReliabilityScore


class GlobalReliabilityScorer:
    """Computes a globally weighted reliability score from per-region scores."""

    def compute(
        self, region_scores: dict[str, float], weights: dict[str, float] | None = None
    ) -> GlobalReliabilityScore:
        if not region_scores:
            return GlobalReliabilityScore(
                score=0.0,
                regions_assessed=0,
                composite_weight=0.0,
                trend="stable",
            )

        if weights is None:
            weights = {region: 1.0 for region in region_scores}

        total_weight = sum(weights.values())
        if total_weight == 0:
            return GlobalReliabilityScore(
                score=0.0,
                regions_assessed=len(region_scores),
                composite_weight=0.0,
                trend="stable",
            )

        weighted_sum = 0.0
        for region, score in region_scores.items():
            w = weights.get(region, 0.0)
            weighted_sum += score * w

        composite_score = weighted_sum / total_weight
        composite_score = max(0.0, min(100.0, composite_score))

        return GlobalReliabilityScore(
            score=round(composite_score, 2),
            regions_assessed=len(region_scores),
            composite_weight=1.0,
            trend="stable",
        )

    @staticmethod
    def trend(current: float, previous: float) -> str:
        if current > previous:
            return "improving"
        elif current < previous:
            return "declining"
        return "stable"
