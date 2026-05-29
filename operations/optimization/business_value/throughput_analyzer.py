from __future__ import annotations

from typing import Any, Dict, Optional

from .schemas import ProductionThroughputIntelligence, PREFIX


class ProductionThroughputAnalyzer:
    """Analyzes production throughput for business value optimization."""

    def __init__(self) -> None:
        pass

    def _extract_tenant_id(self, data: Optional[Dict[str, Any]]) -> str:
        if data and isinstance(data, dict):
            return str(data.get("tenant_id", "default"))
        return "default"

    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tenant_id = self._extract_tenant_id(data)
        throughput_rate = 0.0
        bottleneck_count = 0
        trend: list[str] = []

        if data and isinstance(data, dict):
            throughput_rate = float(data.get("throughput_rate", 0.0))
            bottleneck_count = int(data.get("bottleneck_count", 0))
            trend = list(data.get("throughput_trend", []))

        efficiency = min(throughput_rate / 100.0, 1.0) if throughput_rate > 0 else 0.0

        return {
            "tenant_id": tenant_id,
            "throughput_rate": max(throughput_rate, 0.0),
            "bottleneck_count": max(bottleneck_count, 0),
            "throughput_trend": trend,
            "efficiency_score": min(max(efficiency, 0.0), 1.0),
        }

    def to_schema(self, result: Dict[str, Any]) -> ProductionThroughputIntelligence:
        return ProductionThroughputIntelligence(
            throughput_rate=result["throughput_rate"],
            bottleneck_count=result["bottleneck_count"],
            throughput_trend=result.get("throughput_trend", []),
            efficiency_score=result["efficiency_score"],
            tenant_id=result.get("tenant_id", "default"),
        )
