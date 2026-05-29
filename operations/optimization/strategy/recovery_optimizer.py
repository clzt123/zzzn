"""strategy/recovery_optimizer â?recovery strategy optimization"""

from __future__ import annotations

import uuid

from operations.optimization.strategy.schemas import RecoveryStrategyOptimization


class RecoveryStrategyOptimizer:
    """Optimizes recovery strategies for faster MTTD and reduced MTTR."""

    def optimize(self, data: dict | None = None) -> dict:
        data = data or {}

        current = data.get("current_strategy", "manual-failover")
        current_mttr = data.get("current_mttr_min", 30.0)
        current_mttd = data.get("current_mttd_min", 10.0)

        strategies = {
            "manual-failover": {"mttr": current_mttr, "cost": 1.0},
            "automated-failover": {"mttr": max(1.0, current_mttr * 0.3), "cost": 3.0},
            "self-healing": {"mttr": max(0.5, current_mttr * 0.1), "cost": 5.0},
        }

        best_name = current
        best_mttr = current_mttr
        for name, profile in strategies.items():
            if profile["mttr"] < best_mttr:
                best_mttr = profile["mttr"]
                best_name = name

        improvement = ((current_mttr - best_mttr) / current_mttr * 100) if current_mttr > 0 else 0
        cost_savings = current_mttr * 100  # Simplified cost model

        return {
            "current_strategy": current,
            "optimized_strategy": best_name,
            "improvement_pct": round(improvement, 2),
            "cost_savings": round(cost_savings, 2),
            "risk_reduction_pct": round(min(100.0, improvement * 1.2), 2),
        }

    def to_schema(self, result: dict) -> RecoveryStrategyOptimization:
        return RecoveryStrategyOptimization(
            optimization_id=f"STR-REC-{uuid.uuid4().hex[:8]}",
            current_strategy=result["current_strategy"],
            optimized_strategy=result["optimized_strategy"],
            improvement_pct=result["improvement_pct"],
            cost_savings=result["cost_savings"],
            risk_reduction_pct=result["risk_reduction_pct"],
        )
