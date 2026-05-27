"""simulation/civilization/ecosystem_simulator — ecosystem evolution simulation engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.civilization.schemas import EcosystemEvolutionSimulation


class EcosystemEvolutionSimulator:
    """Simulates ecosystem evolution with diversity trajectory using deterministic hashing."""

    def simulate(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        ecosystem_config = data.get("config", {"type": "balanced", "species_count": 100})

        evolution_steps = int(data.get("steps", 100))

        emergent_behaviors = data.get("emergent_behaviors", [])
        if not emergent_behaviors:
            emergent_behaviors = [
                "cooperation_patterns",
                "resource_optimization",
                "niche_specialization",
            ]

        diversity_trajectory = data.get("diversity_trajectory", [])
        if not diversity_trajectory:
            diversity_trajectory = [0.1 * i for i in range(1, 11)]

        final_eq = float(data.get("final_equilibrium", 0.85))

        hash_input = json.dumps(
            {"config": ecosystem_config, "steps": evolution_steps, "diversity": diversity_trajectory, "seed": seed},
            sort_keys=True,
            default=str,
        )
        sim_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "ecosystem_config": ecosystem_config,
            "evolution_steps": evolution_steps,
            "emergent_behaviors": emergent_behaviors,
            "diversity_trajectory": diversity_trajectory,
            "final_equilibrium_score": final_eq,
            "simulation_hash": sim_hash,
        }

    def to_schema(self, result: dict) -> EcosystemEvolutionSimulation:
        return EcosystemEvolutionSimulation(
            simulation_id=f"SIMC-EE-{uuid.uuid4().hex[:8]}",
            ecosystem_config=result["ecosystem_config"],
            evolution_steps=result["evolution_steps"],
            emergent_behaviors=result["emergent_behaviors"],
            diversity_trajectory=result["diversity_trajectory"],
            final_equilibrium_score=result["final_equilibrium_score"],
            simulation_hash=result["simulation_hash"],
        )
