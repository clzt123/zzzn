"""infrastructure/brain/ai_balancer.py — AIAwareInfrastructureBalancer"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import AIAwareBalancing


class AIAwareInfrastructureBalancer:
    """Performs AI-aware infrastructure load balancing decisions."""

    def balance(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze load distribution and return a balancing result dict."""
        current_load = data.get("current_load_distribution", {})
        target_load = data.get("target_load_distribution", current_load)

        if not current_load:
            current_load = {"us-east": 60.0, "eu-west": 40.0}
        if not target_load:
            target_load = {"us-east": 45.0, "eu-west": 55.0}

        rebalance_actions: list[str] = []
        for node, load in current_load.items():
            target = target_load.get(node, load)
            if abs(load - target) > 5:
                direction = "reduce" if load > target else "increase"
                rebalance_actions.append(
                    f"{direction.capitalize()} traffic to {node} by {abs(load - target):.1f}%"
                )

        traffic_shift = sum(abs(current_load.get(k, 0) - target_load.get(k, 0)) for k in current_load)
        gpu_alloc = data.get("gpu_allocation_percent", 50.0)
        strategy = data.get("balancing_strategy", "ai-weighted")
        preemptible = data.get("preemptible_workloads", [])

        impact_score = 100.0 - (traffic_shift * 2.0)

        return {
            "timestamp": datetime.utcnow(),
            "current_load_distribution": current_load,
            "optimal_load_distribution": target_load,
            "rebalance_actions": rebalance_actions,
            "traffic_shift_percent": round(traffic_shift, 2),
            "ai_model_inference_priority": data.get("ai_model_inference_priority", "high"),
            "gpu_allocation_percent": gpu_alloc,
            "preemptible_workloads": preemptible,
            "balancing_strategy": strategy,
            "estimated_impact_score": round(max(0.0, min(100.0, impact_score)), 2),
        }

    def to_schema(self, result: dict[str, Any]) -> AIAwareBalancing:
        """Convert a balancing result dict to an AIAwareBalancing schema."""
        return AIAwareBalancing(**result)
