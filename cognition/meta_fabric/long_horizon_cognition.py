"""CMF long_horizon_cognition — Long-horizon cognitive projection engine."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from cognition.meta_fabric.schemas import LongHorizonCognition


class LongHorizonCognitionEngine:
    """Projects cognitive scenarios over long time horizons with confidence bands."""

    def project(self, data: dict[str, Any]) -> dict[str, Any]:
        """Generate long-horizon cognitive projections.

        Args:
            data: Dict with optional keys: cognition_id, forecast_horizon_days, scenarios.

        Returns:
            Dict with projected scenarios, confidence bands, and long-term stability.
        """
        cognition_id: str = data.get("cognition_id", str(uuid.uuid4()))
        forecast_horizon_days: int = data.get("forecast_horizon_days", 30)
        raw_scenarios: list[dict[str, Any]] = data.get("scenarios", [])

        if not isinstance(raw_scenarios, list):
            raw_scenarios = []

        projected_scenarios: list[dict[str, Any]] = []
        for s in raw_scenarios:
            if isinstance(s, dict):
                projected_scenarios.append(s)

        # Build confidence bands from scenario data
        confidence_bands: dict[str, float] = {}
        total_weight = 0.0
        for i, scenario in enumerate(projected_scenarios):
            band_label = scenario.get("label", f"scenario_{i}")
            probability = scenario.get("probability", 0.0)
            if isinstance(probability, (int, float)):
                confidence_bands[band_label] = float(probability)
                total_weight += float(probability)

        # Long-term stability: based on number of scenarios and horizon
        num_scenarios = len(projected_scenarios)
        horizon_factor = max(0.1, min(1.0, 365.0 / max(1, forecast_horizon_days)))
        scenario_factor = min(1.0, num_scenarios / 5.0)
        long_term_stability = round(horizon_factor * 0.5 + scenario_factor * 0.5, 4)

        return {
            "cognition_id": cognition_id,
            "forecast_horizon_days": forecast_horizon_days,
            "projected_scenarios": projected_scenarios,
            "confidence_bands": confidence_bands,
            "long_term_stability": long_term_stability,
            "generated_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict[str, Any]) -> LongHorizonCognition:
        """Convert a project result dict to a LongHorizonCognition schema object."""
        return LongHorizonCognition(**result)
