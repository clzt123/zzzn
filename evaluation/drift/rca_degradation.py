"""evaluation/drift/rca_degradation — RCA quality degradation scoring"""

from __future__ import annotations


class RCADegradationScorer:
    """Scores RCA quality degradation using weighted composite of pass rate, hallucination, and citation trends."""

    def __init__(
        self,
        pass_rate_weight: float = 0.4,
        hallucination_weight: float = 0.35,
        citation_weight: float = 0.25,
    ):
        total = pass_rate_weight + hallucination_weight + citation_weight
        self.pass_rate_weight = pass_rate_weight / total
        self.hallucination_weight = hallucination_weight / total
        self.citation_weight = citation_weight / total

    def score(
        self,
        pass_rate_series: list[float],
        hallucination_series: list[float],
        citation_series: list[float],
    ) -> float:
        """Compute weighted degradation score (0.0 = no degradation, 1.0 = severe).

        pass_rate: higher is better, so degradation = 1.0 - current_vs_max_ratio
        hallucination: lower is better, so degradation = current_vs_min_ratio
        citation: higher is better, so degradation = 1.0 - current_vs_max_ratio
        """
        if not pass_rate_series and not hallucination_series and not citation_series:
            return 0.0

        scores: list[float] = []
        weights: list[float] = []

        if pass_rate_series:
            max_pr = max(pass_rate_series)
            current_pr = pass_rate_series[-1]
            pr_degradation = 0.0 if max_pr == 0 else max(0.0, 1.0 - current_pr / max_pr)
            scores.append(pr_degradation)
            weights.append(self.pass_rate_weight)

        if hallucination_series:
            min_hal = min(hallucination_series)
            current_hal = hallucination_series[-1]
            hal_degradation = current_hal - min_hal
            scores.append(max(0.0, min(1.0, hal_degradation)))
            weights.append(self.hallucination_weight)

        if citation_series:
            max_cit = max(citation_series)
            current_cit = citation_series[-1]
            cit_degradation = 0.0 if max_cit == 0 else max(0.0, 1.0 - current_cit / max_cit)
            scores.append(cit_degradation)
            weights.append(self.citation_weight)

        if not weights:
            return 0.0

        total_weight = sum(weights)
        weighted_score = sum(s * w / total_weight for s, w in zip(scores, weights))
        return round(weighted_score, 4)
