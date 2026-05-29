"""cluster_health â?factory cluster health analysis"""

from __future__ import annotations

from operations.reliability.federated.schemas import FactoryClusterHealth


class FactoryClusterHealthAnalyzer:
    """Analyzes health of factory clusters and ranks them."""

    def analyze(self, factory_ids: list[str], scores: dict[str, float]) -> FactoryClusterHealth:
        if not scores:
            return FactoryClusterHealth(
                factory_ids=factory_ids,
                cluster_score=0.0,
                member_scores={},
                worst_performer="",
                best_performer="",
                status="critical",
            )

        cluster_avg = sum(scores.values()) / len(scores)
        cluster_avg = max(0.0, min(100.0, cluster_avg))

        best_performer = max(scores, key=scores.get) if scores else ""
        worst_performer = min(scores, key=scores.get) if scores else ""

        if cluster_avg >= 80:
            status = "healthy"
        elif cluster_avg >= 50:
            status = "degraded"
        else:
            status = "critical"

        return FactoryClusterHealth(
            factory_ids=factory_ids,
            cluster_score=round(cluster_avg, 2),
            member_scores=scores,
            worst_performer=worst_performer,
            best_performer=best_performer,
            status=status,
        )

    @staticmethod
    def rank_clusters(clusters: list[FactoryClusterHealth]) -> list[FactoryClusterHealth]:
        return sorted(clusters, key=lambda c: c.cluster_score, reverse=True)
