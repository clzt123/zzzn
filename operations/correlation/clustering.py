"""operations/correlation/clustering — incident clustering by Jaccard similarity"""

from __future__ import annotations

from operations.correlation.schemas import AlertCluster, AlertRecord


class IncidentClusterer:
    """Clusters alerts by tag similarity using Jaccard index."""

    @staticmethod
    def _jaccard_similarity(a: set[str], b: set[str]) -> float:
        if not a and not b:
            return 1.0
        if not a or not b:
            return 0.0
        return len(a & b) / len(a | b)

    def cluster_by_similarity(
        self, alerts: list[AlertRecord], threshold: float = 0.6
    ) -> list[AlertCluster]:
        """Group alerts into clusters based on Jaccard similarity of their tags."""
        if not alerts:
            return []

        tag_sets = [(alert, set(alert.tags)) for alert in alerts]

        # Simple greedy clustering
        assigned: set[int] = set()
        clusters: list[AlertCluster] = []

        for i, (alert_i, tags_i) in enumerate(tag_sets):
            if i in assigned:
                continue

            cluster_alerts = [alert_i]
            assigned.add(i)

            for j, (alert_j, tags_j) in enumerate(tag_sets):
                if j in assigned:
                    continue
                sim = self._jaccard_similarity(tags_i, tags_j)
                if sim >= threshold:
                    cluster_alerts.append(alert_j)
                    assigned.add(j)

            cluster = AlertCluster(
                cluster_id=f"SIM-{len(clusters) + 1:04d}",
                root_alert=cluster_alerts[0],
                related_alerts=cluster_alerts[1:] if len(cluster_alerts) > 1 else [],
                count=len(cluster_alerts),
            )
            clusters.append(cluster)

        return clusters
