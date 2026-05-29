"""strategy/scaling_strategist â?adaptive scaling strategy computation"""

from __future__ import annotations

import uuid

from operations.optimization.strategy.schemas import AdaptiveScalingStrategy


class AdaptiveScalingStrategist:
    """Determines optimal scaling actions based on load patterns and resource utilization."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        current = data.get("current_scale", 1)
        cpu_util = data.get("cpu_utilization_pct", 50.0)
        memory_util = data.get("memory_utilization_pct", 50.0)
        request_rate = data.get("request_rate_per_sec", 100)
        max_capacity = data.get("max_capacity_per_instance", 200)

        # Determine scaling direction
        load_factor = max(cpu_util, memory_util)

        if load_factor > 80 or request_rate > max_capacity * current * 0.8:
            direction = "up"
            recommended = current + max(1, int((load_factor - 80) / 20))
        elif load_factor < 30 and request_rate < max_capacity * current * 0.3:
            direction = "down"
            recommended = max(1, current - 1)
        else:
            direction = "hold"
            recommended = current

        confidence = min(100.0, 50.0 + abs(load_factor - 50) * 0.8)

        return {
            "target_component": data.get("component", "unknown"),
            "current_scale": current,
            "recommended_scale": recommended,
            "scaling_direction": direction,
            "confidence": round(confidence, 2),
            "reasoning": f"Load={load_factor:.1f}%, Rate={request_rate}/s, Capacity={max_capacity}",
        }

    def to_schema(self, result: dict) -> AdaptiveScalingStrategy:
        return AdaptiveScalingStrategy(
            strategy_id=f"STR-SCALE-{uuid.uuid4().hex[:8]}",
            target_component=result["target_component"],
            current_scale=result["current_scale"],
            recommended_scale=result["recommended_scale"],
            scaling_direction=result["scaling_direction"],
            confidence=result["confidence"],
            reasoning=result["reasoning"],
        )
