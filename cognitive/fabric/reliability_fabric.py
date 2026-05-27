"""cognitive/fabric/reliability_fabric — reliability intelligence fabric"""

from __future__ import annotations

import uuid

from cognitive.fabric.schemas import ReliabilityIntelligence


class ReliabilityIntelligenceFabric:
    """Analyzes reliability data for cross-domain intelligence."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        return {
            "overall_sla_pct": data.get("overall_sla_pct", 100.0),
            "error_budget_remaining_pct": data.get("error_budget_remaining_pct", 100.0),
            "slo_violations_this_month": data.get("slo_violations_this_month", 0),
            "top_failing_components": data.get("top_failing_components", []),
            "mean_time_between_failures_hours": data.get("mean_time_between_failures_hours", 720.0),
        }

    def to_schema(self, result: dict) -> ReliabilityIntelligence:
        return ReliabilityIntelligence(
            intelligence_id=f"CF-REL-{uuid.uuid4().hex[:8]}",
            overall_sla_pct=result["overall_sla_pct"],
            error_budget_remaining_pct=result["error_budget_remaining_pct"],
            slo_violations_this_month=result["slo_violations_this_month"],
            top_failing_components=result["top_failing_components"],
            mean_time_between_failures_hours=result["mean_time_between_failures_hours"],
        )
