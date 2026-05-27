"""operations/reliability/queue_backpressure — queue backpressure monitoring"""

from __future__ import annotations

from operations.reliability.schemas import QueueBackpressureMetrics


class QueueBackpressureMonitor:
    """Monitors queue backpressure and computes health scores."""

    def monitor(
        self,
        queue_depth: int,
        queue_capacity: int,
        oldest_message_age_seconds: float,
        consumer_lag: int = 0,
    ) -> QueueBackpressureMetrics:
        if queue_capacity == 0:
            return QueueBackpressureMetrics(
                backpressure_score=100.0,
                queue_depth=0,
                queue_capacity=0,
                utilization_pct=0.0,
                oldest_message_age_seconds=0.0,
                consumer_lag=0,
            )

        utilization_pct = (queue_depth / queue_capacity) * 100.0

        # Utilization penalty: over 50% starts penalizing, max 50 points
        utilization_penalty = max(0.0, (utilization_pct - 50.0) * 1.0)
        # Age penalty: assume 300s is max acceptable, max 30 points
        age_penalty = min(30.0, (oldest_message_age_seconds / 300.0) * 30.0)
        # Lag penalty: each lag unit costs 2 points, max 20 points
        lag_penalty = min(20.0, consumer_lag * 2.0)

        backpressure_score = max(0.0, 100.0 - utilization_penalty - age_penalty - lag_penalty)

        return QueueBackpressureMetrics(
            backpressure_score=round(backpressure_score, 2),
            queue_depth=queue_depth,
            queue_capacity=queue_capacity,
            utilization_pct=round(utilization_pct, 2),
            oldest_message_age_seconds=round(oldest_message_age_seconds, 2),
            consumer_lag=consumer_lag,
        )
