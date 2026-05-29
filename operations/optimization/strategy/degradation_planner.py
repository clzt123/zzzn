"""strategy/degradation_planner â?dynamic degradation planning"""

from __future__ import annotations

import uuid

from operations.optimization.strategy.schemas import DynamicDegradationPlan


class DynamicDegradationPlanner:
    """Plans graceful degradation levels with triggers and rollback criteria."""

    def plan(self, data: dict | None = None) -> dict:
        data = data or {}

        service_id = data.get("service_id", "unknown")
        criticality = data.get("criticality", "medium")

        levels: list[dict] = [
            {"level": 0, "name": "full", "features": "all", "capacity_pct": 100},
            {"level": 1, "name": "reduced", "features": "non-critical disabled", "capacity_pct": 70},
            {"level": 2, "name": "essential", "features": "critical only", "capacity_pct": 40},
            {"level": 3, "name": "minimal", "features": "life-support only", "capacity_pct": 10},
        ]

        triggers = [
            "error_rate > 5% for 5 minutes",
            "latency_p99 > 2000ms for 3 minutes",
            "dependency_cascade_detected",
        ]
        rollback = [
            "error_rate < 1% for 10 minutes",
            "latency_p99 < 500ms for 5 minutes",
            "dependency_health_restored",
        ]

        return {
            "service_id": service_id,
            "degradation_levels": levels,
            "current_level": 0,
            "trigger_conditions": triggers,
            "rollback_criteria": rollback,
        }

    def to_schema(self, result: dict) -> DynamicDegradationPlan:
        return DynamicDegradationPlan(
            plan_id=f"STR-DEG-{uuid.uuid4().hex[:8]}",
            service_id=result["service_id"],
            degradation_levels=result["degradation_levels"],
            current_level=result["current_level"],
            trigger_conditions=result["trigger_conditions"],
            rollback_criteria=result["rollback_criteria"],
        )
