"""Civilization Resilience Posture Analyzer — multi-factor resilience analysis."""

from __future__ import annotations

from typing import Any

from executive.civilization_command.schemas import CivilizationResiliencePosture


class CivilizationResiliencePostureAnalyzer:
    """Performs multi-factor resilience analysis on civilization systems."""

    def analyze(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze resilience data.

        Args:
            data: Dict with optional keys: posture_id, resilience_score,
                  recovery_capability_pct, adaptation_capacity, shock_absorption,
                  resilience_trajectory.

        Returns:
            Dict with computed resilience metrics.
        """
        posture_id = data.get("posture_id", "CRP-0001")
        resilience_score = float(data.get("resilience_score", 0.0))
        recovery_capability_pct = float(data.get("recovery_capability_pct", 0.0))
        adaptation_capacity = float(data.get("adaptation_capacity", 0.0))
        shock_absorption = float(data.get("shock_absorption", 0.0))
        resilience_trajectory = str(data.get("resilience_trajectory", "STABLE"))

        if resilience_score == 0.0 and (recovery_capability_pct > 0 or adaptation_capacity > 0):
            resilience_score = round(
                (recovery_capability_pct + adaptation_capacity + shock_absorption) / 3.0, 2
            )

        match resilience_score:
            case s if s >= 80:
                resilience_trajectory = "IMPROVING"
            case s if s >= 50:
                resilience_trajectory = "STABLE"
            case s if s > 0:
                resilience_trajectory = "DECLINING"
            case _:
                pass

        # Use provided trajectory if explicit override given
        if data.get("resilience_trajectory") is not None:
            resilience_trajectory = str(data.get("resilience_trajectory"))

        return {
            "posture_id": posture_id,
            "resilience_score": resilience_score,
            "recovery_capability_pct": recovery_capability_pct,
            "adaptation_capacity": adaptation_capacity,
            "shock_absorption": shock_absorption,
            "resilience_trajectory": resilience_trajectory,
        }

    def to_schema(self, data: dict[str, Any]) -> CivilizationResiliencePosture:
        """Convert analysis result dict to a CivilizationResiliencePosture schema."""
        result = self.analyze(data)
        return CivilizationResiliencePosture(**result)
