"""executive/factory_ranking â?per-factory ranking with trend arrows"""

from __future__ import annotations

from operations.executive.schemas import FactoryRanking


class FactoryRankingGenerator:
    """Generates ranked factory listings with trend arrows for executive reporting."""

    def generate(
        self,
        factory_data: list[dict],
    ) -> list[FactoryRanking]:
        if not factory_data:
            return []

        rankings: list[FactoryRanking] = []
        for data in factory_data:
            previous = data.get("previous_score")
            current = data.get("overall_score", 100.0)

            if previous is not None:
                if current > previous + 0.5:
                    trend = "up"
                elif current < previous - 0.5:
                    trend = "down"
                else:
                    trend = "flat"
            else:
                trend = "flat"

            rankings.append(
                FactoryRanking(
                    factory_id=data.get("factory_id", "unknown"),
                    overall_score=round(current, 2),
                    previous_score=round(previous, 2) if previous is not None else None,
                    trend=trend,
                    component_scores=data.get("component_scores", {}),
                )
            )

        # Sort by score descending and assign rank
        rankings.sort(key=lambda r: r.overall_score, reverse=True)
        for i, r in enumerate(rankings):
            r.rank = i + 1

        return rankings
