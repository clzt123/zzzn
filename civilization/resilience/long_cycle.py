"""LongCycleResilienceAnalyzer — analyzes long-cycle adaptive, absorptive, and restorative capacities."""
from __future__ import annotations

import hashlib

from civilization.resilience.schemas import PREFIX, LongCycleSystemResilience


class LongCycleResilienceAnalyzer:
    """Analyzes system resilience over long observation cycles."""

    def run(self, data: dict | None = None) -> dict:
        """Analyze long-cycle resilience from provided data.

        Args:
            data: dict with optional keys: system_identifier, observation_period_years,
                  adaptive_capacity, absorptive_capacity, restorative_capacity,
                  perturbation_history

        Returns:
            dict with analyzed resilience metrics
        """
        if data is None:
            data = {}

        system_identifier = data.get("system_identifier", "")
        observation_period_years = data.get("observation_period_years", 0)
        perturbations = data.get("perturbation_history", [])

        adaptive_capacity = data.get("adaptive_capacity", 0.0)
        absorptive_capacity = data.get("absorptive_capacity", 0.0)
        restorative_capacity = data.get("restorative_capacity", 0.0)

        # Clamp to [0, 1]
        adaptive_capacity = max(0.0, min(1.0, float(adaptive_capacity)))
        absorptive_capacity = max(0.0, min(1.0, float(absorptive_capacity)))
        restorative_capacity = max(0.0, min(1.0, float(restorative_capacity)))

        # Compute resilience index as weighted average
        long_cycle_resilience_index = round(
            (adaptive_capacity * 0.4 + absorptive_capacity * 0.3 + restorative_capacity * 0.3), 4
        )
        long_cycle_resilience_index = max(0.0, min(1.0, long_cycle_resilience_index))

        # Deterministic hash from data content only
        hash_content = (
            f"{system_identifier}|{observation_period_years}|"
            f"{adaptive_capacity:.4f}|{absorptive_capacity:.4f}|{restorative_capacity:.4f}|"
            f"{'|'.join(sorted(perturbations))}"
        )
        resilience_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "system_identifier": system_identifier,
            "observation_period_years": observation_period_years,
            "adaptive_capacity": adaptive_capacity,
            "absorptive_capacity": absorptive_capacity,
            "restorative_capacity": restorative_capacity,
            "perturbation_history": perturbations,
            "long_cycle_resilience_index": long_cycle_resilience_index,
            "resilience_hash": resilience_hash,
        }

    def to_schema(self, result: dict) -> LongCycleSystemResilience:
        """Convert result dict to LongCycleSystemResilience schema."""
        return LongCycleSystemResilience(
            system_identifier=result.get("system_identifier", ""),
            observation_period_years=result.get("observation_period_years", 0),
            adaptive_capacity=result.get("adaptive_capacity", 0.0),
            absorptive_capacity=result.get("absorptive_capacity", 0.0),
            restorative_capacity=result.get("restorative_capacity", 0.0),
            perturbation_history=result.get("perturbation_history", []),
            long_cycle_resilience_index=result.get("long_cycle_resilience_index", 0.0),
            resilience_hash=result.get("resilience_hash", ""),
        )
