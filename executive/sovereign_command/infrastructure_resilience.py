"""executive/sovereign_command/infrastructure_resilience.py — infrastructure resilience index analyzer"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import InfrastructureResilienceIndex


class InfrastructureResilienceAnalyzer:
    """Computes global infrastructure resilience index with trajectory tracking."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}
        redundancy = data.get("redundancy_score", 100.0)
        failover = data.get("failover_readiness_pct", 100.0)
        rto = data.get("recovery_time_objective_minutes", 0.0)

        rto_score = max(0, 100.0 - rto) if rto < 100 else 0.0
        overall = redundancy * 0.35 + failover * 0.35 + rto_score * 0.30
        trajectory = "improving" if overall > 85 else "stable" if overall > 50 else "declining"

        return {
            "overall_resilience_pct": round(overall, 2),
            "redundancy_score": redundancy,
            "failover_readiness_pct": failover,
            "recovery_time_objective_minutes": rto,
            "resilience_trajectory": trajectory,
        }

    def to_schema(self, result: dict) -> InfrastructureResilienceIndex:
        return InfrastructureResilienceIndex(
            resilience_id=f"ESC-IRI-{uuid.uuid4().hex[:8]}",
            overall_resilience_pct=result.get("overall_resilience_pct", 100.0),
            redundancy_score=result.get("redundancy_score", 100.0),
            failover_readiness_pct=result.get("failover_readiness_pct", 100.0),
            recovery_time_objective_minutes=result.get("recovery_time_objective_minutes", 0.0),
            resilience_trajectory=result.get("resilience_trajectory", "improving"),
        )
