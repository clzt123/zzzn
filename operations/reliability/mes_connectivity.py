"""operations/reliability/mes_connectivity — MES connectivity health scoring"""

from __future__ import annotations

from datetime import datetime

from operations.reliability.schemas import MESConnectivityHealth


class MESConnectivityScorer:
    """Scores MES connectivity health based on failure rate and response times."""

    def score(
        self,
        total_requests: int,
        failures: int,
        avg_response_time_ms: float,
        last_success_timestamp: datetime | None = None,
    ) -> MESConnectivityHealth:
        if total_requests == 0:
            return MESConnectivityHealth(
                health_score=100.0,
                total_requests=0,
                failures=0,
            )

        failure_rate = failures / total_requests
        # Failure penalty: each percentage point costs 2 points, max 60
        failure_penalty = min(60.0, failure_rate * 100.0 * 2.0)
        # Latency penalty: assume 5s is max acceptable, max 40 points
        latency_penalty = min(40.0, (avg_response_time_ms / 5000.0) * 40.0)
        health_score = max(0.0, 100.0 - failure_penalty - latency_penalty)

        return MESConnectivityHealth(
            health_score=round(health_score, 2),
            total_requests=total_requests,
            failures=failures,
            avg_response_time_ms=round(avg_response_time_ms, 2),
            last_success_timestamp=last_success_timestamp,
        )
