from __future__ import annotations

from typing import Any, Dict, Optional

from .schemas import DowntimePreventionOptimization, PREFIX


class DowntimePreventionOptimizer:
    """Optimizes downtime prevention strategies for business value."""

    def __init__(self) -> None:
        pass

    def _extract_tenant_id(self, data: Optional[Dict[str, Any]]) -> str:
        if data and isinstance(data, dict):
            return str(data.get("tenant_id", "default"))
        return "default"

    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tenant_id = self._extract_tenant_id(data)
        downtime_hours_before = 0.0
        downtime_hours_after = 0.0
        prevented_incidents = 0

        if data and isinstance(data, dict):
            downtime_hours_before = float(data.get("downtime_hours_before", 0.0))
            downtime_hours_after = float(data.get("downtime_hours_after", 0.0))
            prevented_incidents = int(data.get("prevented_incidents", 0))

        downtime_hours_before = max(downtime_hours_before, 0.0)
        downtime_hours_after = max(downtime_hours_after, 0.0)

        if downtime_hours_before > 0:
            prevention = max((downtime_hours_before - downtime_hours_after) / downtime_hours_before, 0.0)
        else:
            prevention = 1.0 if downtime_hours_after == 0.0 else 0.0

        return {
            "tenant_id": tenant_id,
            "downtime_hours_before": downtime_hours_before,
            "downtime_hours_after": downtime_hours_after,
            "prevention_score": min(prevention, 1.0),
            "prevented_incidents": max(prevented_incidents, 0),
        }

    def to_schema(self, result: Dict[str, Any]) -> DowntimePreventionOptimization:
        return DowntimePreventionOptimization(
            downtime_hours_before=result["downtime_hours_before"],
            downtime_hours_after=result["downtime_hours_after"],
            prevention_score=result["prevention_score"],
            prevented_incidents=result["prevented_incidents"],
            tenant_id=result.get("tenant_id", "default"),
        )
