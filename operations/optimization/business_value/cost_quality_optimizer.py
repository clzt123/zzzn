from __future__ import annotations

from typing import Any, Dict, Optional

from .schemas import CostVsQualityOptimization, PREFIX


class CostVsQualityOptimizer:
    """Optimizes cost vs quality tradeoffs for business value."""

    def __init__(self) -> None:
        pass

    def _extract_tenant_id(self, data: Optional[Dict[str, Any]]) -> str:
        if data and isinstance(data, dict):
            return str(data.get("tenant_id", "default"))
        return "default"

    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tenant_id = self._extract_tenant_id(data)
        cost_savings = 0.0
        quality_score = 0.0
        curve: list[str] = []

        if data and isinstance(data, dict):
            cost_savings = float(data.get("cost_savings", 0.0))
            quality_score = float(data.get("quality_score", 0.0))
            curve = list(data.get("cost_quality_curve", []))

        if cost_savings > 0:
            ratio = min(quality_score / (1.0 + cost_savings / 1000.0), 1.0)
        else:
            ratio = quality_score

        return {
            "tenant_id": tenant_id,
            "cost_savings": max(cost_savings, 0.0),
            "quality_score": min(max(quality_score, 0.0), 1.0),
            "optimization_ratio": ratio,
            "cost_quality_curve": curve,
        }

    def to_schema(self, result: Dict[str, Any]) -> CostVsQualityOptimization:
        return CostVsQualityOptimization(
            cost_savings=result["cost_savings"],
            quality_score=result["quality_score"],
            optimization_ratio=result["optimization_ratio"],
            cost_quality_curve=result.get("cost_quality_curve", []),
            tenant_id=result.get("tenant_id", "default"),
        )
