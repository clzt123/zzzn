from __future__ import annotations

from typing import Any, Dict, Optional

from .schemas import ROIScoring, PREFIX


class ROIScorer:
    """Computes ROI ratio and payback period for business value assessment."""

    def __init__(self) -> None:
        pass

    def _extract_tenant_id(self, data: Optional[Dict[str, Any]]) -> str:
        if data and isinstance(data, dict):
            return str(data.get("tenant_id", "default"))
        return "default"

    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tenant_id = self._extract_tenant_id(data)
        investment_cost = 0.0
        return_value = 0.0
        attribution: list[str] = []

        if data and isinstance(data, dict):
            investment_cost = float(data.get("investment_cost", 0.0))
            return_value = float(data.get("return_value", 0.0))
            attribution = list(data.get("roi_attribution", []))

        investment_cost = max(investment_cost, 0.0)
        return_value = max(return_value, 0.0)

        if investment_cost > 0:
            roi_ratio = return_value / investment_cost
            payback_period_days = investment_cost / (return_value / 365.0) if return_value > 0 else 0.0
        else:
            roi_ratio = 0.0
            payback_period_days = 0.0

        return {
            "tenant_id": tenant_id,
            "investment_cost": investment_cost,
            "return_value": return_value,
            "roi_ratio": max(roi_ratio, 0.0),
            "payback_period_days": max(payback_period_days, 0.0),
            "roi_attribution": attribution,
        }

    def to_schema(self, result: Dict[str, Any]) -> ROIScoring:
        return ROIScoring(
            investment_cost=result["investment_cost"],
            return_value=result["return_value"],
            roi_ratio=result["roi_ratio"],
            payback_period_days=result["payback_period_days"],
            roi_attribution=result.get("roi_attribution", []),
            tenant_id=result.get("tenant_id", "default"),
        )
