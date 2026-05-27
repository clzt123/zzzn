"""operations/cost/anomaly_detection — Z-score on time-series cost data"""

from __future__ import annotations

import math
import uuid

from operations.cost.schemas import AnomalyCostDetection


class CostAnomalyDetector:
    """Detects cost anomalies using Z-score analysis on historical data."""

    def detect(
        self,
        vendor: str,
        current_cost: float,
        historical_costs: list[float] | None = None,
        threshold: float = 2.0,
    ) -> AnomalyCostDetection:
        detection_id = f"anomaly-{uuid.uuid4().hex[:8]}"

        if not historical_costs or len(historical_costs) < 3:
            return AnomalyCostDetection(
                detection_id=detection_id,
                vendor=vendor,
                current_cost=current_cost,
            )

        mean = sum(historical_costs) / len(historical_costs)
        variance = sum((c - mean) ** 2 for c in historical_costs) / len(historical_costs)
        std_dev = math.sqrt(variance) if variance > 0 else 0.01

        z_score = (current_cost - mean) / std_dev
        is_anomaly = abs(z_score) > threshold

        if not is_anomaly:
            severity = "none"
        elif abs(z_score) < 3.0:
            severity = "low"
        elif abs(z_score) < 4.0:
            severity = "medium"
        elif abs(z_score) < 5.0:
            severity = "high"
        else:
            severity = "critical"

        return AnomalyCostDetection(
            detection_id=detection_id,
            vendor=vendor,
            current_cost=round(current_cost, 4),
            mean_cost=round(mean, 4),
            z_score=round(z_score, 4),
            is_anomaly=is_anomaly,
            severity=severity,
        )
