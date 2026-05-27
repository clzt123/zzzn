"""operations/reliability/factory_score — per-factory reliability scoring"""

from __future__ import annotations

from operations.reliability.schemas import FactoryReliabilityScore


class FactoryReliabilityScorer:
    """Computes per-factory reliability score from component metrics."""

    def score(
        self,
        factory_id: str,
        components: dict[str, float],
    ) -> FactoryReliabilityScore:
        if not components:
            return FactoryReliabilityScore(
                factory_id=factory_id,
                overall_score=100.0,
                components={},
            )

        overall = sum(components.values()) / len(components)

        return FactoryReliabilityScore(
            factory_id=factory_id,
            overall_score=round(overall, 2),
            components=components,
        )
