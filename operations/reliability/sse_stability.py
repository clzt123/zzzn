"""operations/reliability/sse_stability — SSE connection stability scoring"""

from __future__ import annotations

from operations.reliability.schemas import SSEStabilityMetrics


class SSEStabilityScorer:
    """Scores SSE connection stability based on drop and reconnection rates."""

    def score(
        self,
        connection_drops: int,
        total_connections: int,
        avg_reconnect_time_ms: float,
        total_window_minutes: int,
    ) -> SSEStabilityMetrics:
        drop_rate = connection_drops / total_connections if total_connections > 0 else 0.0
        reconnection_rate = (
            connection_drops / total_connections if total_connections > 0 else 0.0
        )

        # Stability: penalize for drops (max 50 point penalty) and high reconnect time (max 50 point penalty)
        drop_penalty = min(50.0, drop_rate * 100.0)
        time_penalty = min(50.0, (avg_reconnect_time_ms / 5000.0) * 50.0)
        stability_score = max(0.0, 100.0 - drop_penalty - time_penalty)

        return SSEStabilityMetrics(
            drop_rate=round(drop_rate, 4),
            reconnection_rate=round(reconnection_rate, 4),
            avg_reconnect_time_ms=round(avg_reconnect_time_ms, 2),
            stability_score=round(stability_score, 2),
            total_connections=total_connections,
            total_drops=connection_drops,
        )
