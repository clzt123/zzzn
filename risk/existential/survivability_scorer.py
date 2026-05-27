"""risk/existential/survivability_scorer — multi-dimensional civilization survivability scoring"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.existential.schemas import CivilizationSurvivabilityScore

PREFIX = "REX"


class CivilizationSurvivabilityScorer:
    """Scores civilization survivability across adaptive capacity, resource resilience, and governance adaptability."""

    def score(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        adaptive_input = float(data.get("adaptive_capacity", 50.0))
        resource_input = float(data.get("resource_resilience", 50.0))
        governance_input = float(data.get("governance_adaptability", 50.0))
        stress_factors = data.get("stress_factors", [])
        resilience_bonus = float(data.get("resilience_bonus", 0.0))

        # Clamp individual dimensions
        adaptive_capacity = round(max(0.0, min(100.0, adaptive_input)), 2)
        resource_resilience = round(max(0.0, min(100.0, resource_input)), 2)
        governance_adaptability = round(max(0.0, min(100.0, governance_input)), 2)

        # Stress penalty: each stress factor reduces scores slightly
        stress_count = len(stress_factors) if isinstance(stress_factors, list) else 0
        stress_penalty = stress_count * 3.0

        # Weighted overall survivability
        weights = {"adaptive": 0.35, "resource": 0.30, "governance": 0.35}
        weighted_sum = (
            weights["adaptive"] * max(0.0, adaptive_capacity - stress_penalty)
            + weights["resource"] * max(0.0, resource_resilience - stress_penalty)
            + weights["governance"] * max(0.0, governance_adaptability - stress_penalty)
        )

        # Apply resilience bonus
        overall_survivability = round(max(0.0, min(100.0, weighted_sum + resilience_bonus)), 2)

        # Hash dimensions for tracking
        hash_input = f"a{adaptive_capacity}|r{resource_resilience}|g{governance_adaptability}|o{overall_survivability}"
        _ = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "adaptive_capacity": adaptive_capacity,
            "resource_resilience": resource_resilience,
            "governance_adaptability": governance_adaptability,
            "overall_survivability": overall_survivability,
        }

    def to_schema(self, result: dict[str, Any]) -> CivilizationSurvivabilityScore:
        return CivilizationSurvivabilityScore(
            survivability_id=f"{PREFIX}-SUV-{uuid.uuid4().hex[:8]}",
            adaptive_capacity=result["adaptive_capacity"],
            resource_resilience=result["resource_resilience"],
            governance_adaptability=result["governance_adaptability"],
            overall_survivability=result["overall_survivability"],
        )
