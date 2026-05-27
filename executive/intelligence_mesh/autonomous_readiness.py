"""executive/intelligence_mesh/autonomous_readiness — autonomous readiness index"""

from __future__ import annotations

import uuid

from executive.intelligence_mesh.schemas import AutonomousReadinessIndex


class AutonomousReadinessAnalyzer:
    """Analyzes autonomous readiness index across the enterprise."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        automation = data.get("automation_coverage_pct", 0.0)
        self_healing = data.get("self_healing_coverage_pct", 0.0)
        gates = data.get("human_in_the_loop_gates", 0)

        overall = automation * 0.40 + self_healing * 0.40 + max(0, 100 - gates * 5) * 0.20

        return {
            "overall_readiness_pct": round(min(100.0, overall), 2),
            "automation_coverage_pct": automation,
            "human_in_the_loop_gates": gates,
            "self_healing_coverage_pct": self_healing,
        }

    def to_schema(self, result: dict) -> AutonomousReadinessIndex:
        return AutonomousReadinessIndex(
            index_id=f"EIM-ARI-{uuid.uuid4().hex[:8]}",
            overall_readiness_pct=result["overall_readiness_pct"],
            automation_coverage_pct=result["automation_coverage_pct"],
            human_in_the_loop_gates=result["human_in_the_loop_gates"],
            self_healing_coverage_pct=result["self_healing_coverage_pct"],
        )
