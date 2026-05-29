"""strategy/vendor_simulator â?vendor strategy simulation"""

from __future__ import annotations

import uuid

from operations.optimization.strategy.schemas import VendorStrategySimulation


class VendorStrategySimulator:
    """Simulates multi-vendor strategies to identify optimal sourcing decisions."""

    def simulate(self, data: dict | None = None) -> dict:
        data = data or {}

        vendors = data.get("vendors", [])

        evaluated: list[dict] = []
        for v in vendors:
            cost = v.get("cost", 1000)
            reliability = v.get("reliability", 95.0)
            compliance = v.get("compliance", 90.0)
            performance = v.get("performance", 80.0)

            score = reliability * 0.35 + (200 - cost / 10) * 0.25 + compliance * 0.25 + performance * 0.15
            evaluated.append({**v, "strategy_score": round(score, 2)})

        evaluated.sort(key=lambda x: x.get("strategy_score", 0), reverse=True)

        recommended = evaluated[0]["name"] if evaluated else "none"
        cost_comparison = {v["name"]: v.get("cost", 0) for v in evaluated}
        risk_assessment = {v["name"]: 100 - v.get("reliability", 95) for v in evaluated}

        return {
            "vendors_evaluated": len(evaluated),
            "recommended_vendor": recommended,
            "cost_comparison": cost_comparison,
            "risk_assessment": risk_assessment,
            "strategy_rankings": evaluated,
        }

    def to_schema(self, result: dict) -> VendorStrategySimulation:
        return VendorStrategySimulation(
            simulation_id=f"STR-VEND-{uuid.uuid4().hex[:8]}",
            vendors_evaluated=result["vendors_evaluated"],
            recommended_vendor=result["recommended_vendor"],
            cost_comparison=result["cost_comparison"],
            risk_assessment=result["risk_assessment"],
            strategy_rankings=result["strategy_rankings"],
        )
