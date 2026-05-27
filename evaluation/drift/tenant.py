"""evaluation/drift/tenant — per-factory (tenant) drift detection"""

from __future__ import annotations

from evaluation.drift.schemas import TenantDriftSnapshot
from evaluation.drift.anomaly import AnomalyScorer


class TenantDriftDetector:
    """Detects per-tenant (per-factory) metric degradation against historical baselines."""

    def __init__(self, anomaly_scorer: AnomalyScorer | None = None):
        self.anomaly_scorer = anomaly_scorer or AnomalyScorer()

    def detect(
        self,
        tenant_id: str,
        metric_name: str,
        historical_values: list[float],
        current_value: float,
    ) -> TenantDriftSnapshot:
        """Detect drift for a single tenant metric."""
        if not historical_values:
            return TenantDriftSnapshot(
                tenant_id=tenant_id,
                metric_name=metric_name,
                current_value=current_value,
            )

        historical_mean = sum(historical_values) / len(historical_values)
        deviation = current_value - historical_mean

        anomaly = self.anomaly_scorer.combined_score(historical_values, current_value)
        drift_detected = anomaly.is_anomaly or abs(deviation) > 2.0 * (
            (sum((x - historical_mean) ** 2 for x in historical_values) / len(historical_values)) ** 0.5
            if len(historical_values) > 1
            else 0.0
        )

        return TenantDriftSnapshot(
            tenant_id=tenant_id,
            metric_name=metric_name,
            historical_mean=round(historical_mean, 4),
            current_value=round(current_value, 4),
            deviation=round(deviation, 4),
            anomaly=anomaly,
            drift_detected=drift_detected,
        )
