"""executive/sovereign_command/readiness_trajectory.py — autonomous readiness trajectory projector"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import AutonomousReadinessTrajectory


class AutonomousReadinessTrajectoryProjector:
    """Projects autonomous readiness trajectory with confidence intervals."""

    def project(self, data: dict | None = None) -> dict:
        data = data or {}
        current = data.get("current_readiness_pct", 0.0)
        acceleration = data.get("acceleration_factor", 0.0)

        projected_30 = min(100.0, current + acceleration * 1)
        projected_90 = min(100.0, current + acceleration * 3)
        projected_365 = min(100.0, current + acceleration * 12)

        trajectory_confidence = max(70.0, 95.0 - len(data.get("uncertainties", [])) * 5.0)

        return {
            "current_readiness_pct": current,
            "projected_readiness_30d": round(projected_30, 2),
            "projected_readiness_90d": round(projected_90, 2),
            "projected_readiness_365d": round(projected_365, 2),
            "acceleration_factor": acceleration,
            "trajectory_confidence_pct": round(trajectory_confidence, 2),
        }

    def to_schema(self, result: dict) -> AutonomousReadinessTrajectory:
        return AutonomousReadinessTrajectory(
            trajectory_id=f"ESC-ART-{uuid.uuid4().hex[:8]}",
            current_readiness_pct=result.get("current_readiness_pct", 0.0),
            projected_readiness_30d=result.get("projected_readiness_30d", 0.0),
            projected_readiness_90d=result.get("projected_readiness_90d", 0.0),
            projected_readiness_365d=result.get("projected_readiness_365d", 0.0),
            acceleration_factor=result.get("acceleration_factor", 0.0),
            trajectory_confidence_pct=result.get("trajectory_confidence_pct", 95.0),
        )
