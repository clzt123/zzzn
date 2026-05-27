from __future__ import annotations

import uuid
from typing import Any

from simulation.metacivilization.schemas import PREFIX, MetaGovernanceFutureModel


class MetaGovernanceFutureModelEngine:
    """Models governance trajectories into the distant future."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data: dict[str, Any] = data or {}

    def run(self) -> dict[str, Any]:
        trajectories: list[str] = self.data.get(
            "trajectories",
            [
                "democratic_consensus",
                "technocratic_meritocracy",
                "federated_sovereignty",
                "ai_augmented_governance",
                "direct_deliberative_democracy",
            ],
        )
        branching_factor: int = self.data.get(
            "branching_factor", max(2, len(trajectories))
        )
        horizon_years: float = self.data.get("horizon_years", len(trajectories) * 100.0)

        model_confidence: float = min(
            1.0,
            0.5 + (len(trajectories) / 20.0) + (branching_factor / 40.0),
        )

        return {
            "model_id": f"{PREFIX}-MGF-{uuid.uuid4().hex[:8]}",
            "governance_trajectories": trajectories,
            "branching_factor": branching_factor,
            "model_confidence": round(model_confidence, 4),
            "horizon_coverage_years": horizon_years,
        }

    def to_schema(self, result: dict[str, Any]) -> MetaGovernanceFutureModel:
        return MetaGovernanceFutureModel(
            model_id=result["model_id"],
            governance_trajectories=result["governance_trajectories"],
            branching_factor=result["branching_factor"],
            model_confidence=result["model_confidence"],
            horizon_coverage_years=result["horizon_coverage_years"],
        )
