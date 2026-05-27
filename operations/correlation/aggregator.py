"""operations/correlation/aggregator — multi-alert aggregation and deduplication"""

from __future__ import annotations

from operations.correlation.schemas import AlertCluster, AlertRecord
from operations.correlation.fingerprint import AlertFingerprinter


class AlertAggregator:
    """Aggregates related alerts into clusters, removing duplicates."""

    def __init__(self, fingerprinter: AlertFingerprinter | None = None):
        self.fingerprinter = fingerprinter or AlertFingerprinter()

    def aggregate(self, alerts: list[AlertRecord]) -> list[AlertCluster]:
        """Group alerts by fingerprint and service into clusters."""
        if not alerts:
            return []

        # Group by fingerprint
        fp_map: dict[str, list[AlertRecord]] = {}
        for alert in alerts:
            fp = self.fingerprinter.fingerprint(alert)
            fp_map.setdefault(fp, []).append(alert)

        clusters: list[AlertCluster] = []
        for i, (fp, group) in enumerate(fp_map.items()):
            # First alert in each fingerprint group is the "root" alert
            root = group[0]
            related = group[1:] if len(group) > 1 else []
            cluster = AlertCluster(
                cluster_id=f"CLUSTER-{i + 1:04d}",
                root_alert=root,
                related_alerts=related,
                count=len(group),
                fingerprint=fp,
            )
            clusters.append(cluster)

        # Sort by count descending
        clusters.sort(key=lambda c: c.count, reverse=True)
        return clusters
