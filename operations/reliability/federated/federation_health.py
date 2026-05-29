"""federation_health â?federation health index computation"""

from __future__ import annotations

from operations.reliability.federated.schemas import FederationHealthIndex


class FederationHealthIndexer:
    """Computes the overall health index for a federated system."""

    DEGRADATION_THRESHOLD = 60.0

    def compute(
        self,
        region_scores: dict[str, float],
        factory_cluster_scores: dict[str, float] | None = None,
    ) -> FederationHealthIndex:
        if factory_cluster_scores is None:
            factory_cluster_scores = {}

        if not region_scores:
            return FederationHealthIndex(
                overall_health_score=0.0,
                region_scores={},
                factory_cluster_scores=factory_cluster_scores,
                degradation_count=0,
                healthy=False,
            )

        average_score = sum(region_scores.values()) / len(region_scores)
        average_score = max(0.0, min(100.0, average_score))

        degradation_count = sum(
            1 for score in region_scores.values() if score < self.DEGRADATION_THRESHOLD
        )
        # Also count factory clusters below threshold
        degradation_count += sum(
            1 for score in factory_cluster_scores.values() if score < self.DEGRADATION_THRESHOLD
        )

        return FederationHealthIndex(
            overall_health_score=round(average_score, 2),
            region_scores=region_scores,
            factory_cluster_scores=factory_cluster_scores,
            degradation_count=degradation_count,
            healthy=self.is_healthy_result(average_score, degradation_count),
        )

    @staticmethod
    def is_healthy(index: FederationHealthIndex) -> bool:
        return FederationHealthIndexer.is_healthy_result(
            index.overall_health_score, index.degradation_count
        )

    @staticmethod
    def is_healthy_result(overall_health_score: float, degradation_count: int) -> bool:
        if overall_health_score < FederationHealthIndexer.DEGRADATION_THRESHOLD:
            return False
        if degradation_count > 0:
            return False
        return True
