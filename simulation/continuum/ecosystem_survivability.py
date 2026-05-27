"""simulation/continuum/ecosystem_survivability — ecosystem survivability simulation"""

from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any

from simulation.continuum.schemas import PREFIX, EcosystemSurvivabilitySimulation


class EcosystemSurvivabilitySimulator:
    """Simulates ecosystem survivability across configurable steps with probability scoring."""

    def simulate(self, data: dict[str, Any] | None = None, seed: int = 42) -> dict[str, Any]:
        data = data or {}

        ecosystem_config = data.get("ecosystem_config", {})
        steps = int(data.get("simulation_steps", 10))
        base_probability = float(data.get("base_probability", 0.85))

        # Default config if none provided
        if not ecosystem_config:
            ecosystem_config = {
                "species_count": 1000,
                "carrying_capacity": 1_000_000,
                "mutation_rate": 0.001,
                "interstellar_habitats": 5,
            }

        # Build deterministic survivability trajectory using seed-driven progression
        trajectory: list[str] = []
        current_probability = base_probability

        for step in range(steps):
            # Deterministic decay / recovery: use seed to drive stability
            phase = step % 5
            if phase == 0:
                current_probability = min(1.0, current_probability * 1.02)
            elif phase == 1:
                current_probability = max(0.0, current_probability * 0.995)
            elif phase == 2:
                current_probability = min(1.0, current_probability * 1.01)
            elif phase == 3:
                current_probability = max(0.0, current_probability * 0.998)
            else:
                current_probability = min(1.0, current_probability * 1.005)

            trajectory.append(
                f"step_{step:04d}::survival_prob_{current_probability:.6f}"
            )

        return {
            "ecosystem_config": ecosystem_config,
            "survivability_trajectory": trajectory,
            "simulation_steps": steps,
            "survival_probability": round(current_probability, 6),
            "seed": seed,
        }

    def to_schema(self, result: dict[str, Any]) -> EcosystemSurvivabilitySimulation:
        return EcosystemSurvivabilitySimulation(
            simulation_id=f"{PREFIX}-ESS-{uuid.uuid4().hex[:8]}",
            ecosystem_config=result["ecosystem_config"],
            survivability_trajectory=result["survivability_trajectory"],
            simulation_steps=result["simulation_steps"],
            survival_probability=result["survival_probability"],
        )
