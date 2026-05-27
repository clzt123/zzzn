"""operations/reliability/llm_timeout — LLM timeout rate tracking"""

from __future__ import annotations

from operations.reliability.schemas import LLMTimeoutMetrics


class LLMTimeoutTracker:
    """Tracks LLM timeout rates and computes latency health scores."""

    def track(
        self,
        total_calls: int,
        timeouts: int,
        avg_latency_ms: float,
        p95_latency_ms: float,
        window_minutes: int,
    ) -> LLMTimeoutMetrics:
        timeout_rate = timeouts / total_calls if total_calls > 0 else 0.0

        # Latency health: penalize for high p95 latency
        # Assume 30s is the upper bound for acceptable p95
        latency_penalty = min(50.0, (p95_latency_ms / 30000.0) * 50.0)
        # Timeout penalty: each percentage point of timeout rate costs 5 points
        timeout_penalty = min(50.0, timeout_rate * 100.0 * 5.0)
        latency_health_score = max(0.0, 100.0 - latency_penalty - timeout_penalty)

        return LLMTimeoutMetrics(
            timeout_rate=round(timeout_rate, 4),
            total_calls=total_calls,
            timeouts=timeouts,
            avg_latency_ms=round(avg_latency_ms, 2),
            p95_latency_ms=round(p95_latency_ms, 2),
            latency_health_score=round(latency_health_score, 2),
        )
