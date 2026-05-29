"""strategy/horizon_planner â?long-horizon reliability planning"""

from __future__ import annotations

import uuid

from operations.optimization.strategy.schemas import LongHorizonReliabilityPlan


class LongHorizonReliabilityPlanner:
    """Plans long-horizon reliability improvements with milestone tracking."""

    def plan(self, data: dict | None = None) -> dict:
        data = data or {}

        horizon = data.get("horizon_months", 12)
        current = data.get("current_reliability", 99.5)
        target = data.get("target_reliability", 99.99)
        budget = data.get("annual_budget", 100000.0)

        gap = max(0.0, target - current)
        projected = min(target, current + gap * 0.7)  # Assume 70% achievable
        investment = gap * budget * 0.02  # 2% per 0.1% improvement

        milestones: list[dict] = []
        months_per_stage = horizon // 3
        for i in range(3):
            milestones.append({
                "stage": i + 1,
                "month": (i + 1) * months_per_stage,
                "target_reliability": round(current + gap * (i + 1) / 3, 4),
                "investment": round(investment / 3, 0),
            })

        return {
            "horizon_months": horizon,
            "target_reliability": target,
            "projected_reliability": round(projected, 4),
            "investment_required": round(investment, 0),
            "milestones": milestones,
        }

    def to_schema(self, result: dict) -> LongHorizonReliabilityPlan:
        return LongHorizonReliabilityPlan(
            plan_id=f"STR-HORIZ-{uuid.uuid4().hex[:8]}",
            horizon_months=result["horizon_months"],
            target_reliability=result["target_reliability"],
            projected_reliability=result["projected_reliability"],
            investment_required=result["investment_required"],
            milestones=result["milestones"],
        )
