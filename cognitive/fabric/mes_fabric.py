"""cognitive/fabric/mes_fabric — MES intelligence fabric for production intelligence"""

from __future__ import annotations

import uuid

from cognitive.fabric.schemas import MESIntelligence


class MESIntelligenceFabric:
    """Analyzes Manufacturing Execution System data for cross-domain intelligence."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        oee = data.get("oee_pct", 85.0)
        quality_yield = data.get("quality_yield_pct", 98.0)
        active_lines = data.get("production_lines_active", 5)
        bottlenecks = data.get("bottleneck_stations", [])
        signals = data.get("cross_domain_signals", {})

        shutdown_risk = max(0.0, 100.0 - (oee * 0.5 + quality_yield * 0.3 + (100 - len(bottlenecks) * 5) * 0.2))

        return {
            "production_lines_active": active_lines,
            "oee_pct": oee,
            "quality_yield_pct": quality_yield,
            "bottleneck_stations": bottlenecks,
            "shutdown_risk_pct": round(shutdown_risk, 2),
            "cross_domain_signals": signals,
        }

    def to_schema(self, result: dict) -> MESIntelligence:
        return MESIntelligence(
            intelligence_id=f"CF-MES-{uuid.uuid4().hex[:8]}",
            production_lines_active=result["production_lines_active"],
            oee_pct=result["oee_pct"],
            quality_yield_pct=result["quality_yield_pct"],
            bottleneck_stations=result["bottleneck_stations"],
            shutdown_risk_pct=result["shutdown_risk_pct"],
            cross_domain_signals=result["cross_domain_signals"],
        )
