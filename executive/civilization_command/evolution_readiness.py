"""Autonomous Evolution Readiness Analyzer — projects autonomy evolution trajectory."""

from __future__ import annotations

from typing import Any

from executive.civilization_command.schemas import AutonomousEvolutionReadiness


class AutonomousEvolutionReadinessAnalyzer:
    """Projects autonomous evolution readiness and trajectory."""

    def analyze(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze evolution readiness data.

        Args:
            data: Dict with optional keys: readiness_id, current_autonomy_level,
                  projected_autonomy_30d, projected_autonomy_90d, evolution_gates.

        Returns:
            Dict with computed evolution readiness metrics.
        """
        readiness_id = data.get("readiness_id", "AER-0001")
        current_autonomy_level = float(data.get("current_autonomy_level", 0.0))
        projected_autonomy_30d = float(data.get("projected_autonomy_30d", 0.0))
        projected_autonomy_90d = float(data.get("projected_autonomy_90d", 0.0))
        evolution_gates = list(data.get("evolution_gates", []))

        if projected_autonomy_30d == 0.0:
            projected_autonomy_30d = round(current_autonomy_level * 1.05, 2)
        if projected_autonomy_90d == 0.0:
            projected_autonomy_90d = round(current_autonomy_level * 1.15, 2)

        readiness_score = round(
            (current_autonomy_level * 0.5 + projected_autonomy_30d * 0.3 + projected_autonomy_90d * 0.2),
            2,
        )

        return {
            "readiness_id": readiness_id,
            "current_autonomy_level": current_autonomy_level,
            "projected_autonomy_30d": projected_autonomy_30d,
            "projected_autonomy_90d": projected_autonomy_90d,
            "evolution_gates": evolution_gates,
            "readiness_score": readiness_score,
        }

    def to_schema(self, data: dict[str, Any]) -> AutonomousEvolutionReadiness:
        """Convert analysis result dict to an AutonomousEvolutionReadiness schema."""
        result = self.analyze(data)
        return AutonomousEvolutionReadiness(**result)
