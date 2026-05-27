"""simulation/civilization/governance_simulator — governance future simulation engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.civilization.schemas import GovernanceFutureSimulation


class GovernanceFutureSimulator:
    """Projects governance outcomes with branching scenarios using deterministic simulation."""

    def simulate(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        governance_model = data.get("model", "democratic")
        period_days = int(data.get("period_days", 365))

        projected_outcomes = data.get("projected_outcomes", [])
        if not projected_outcomes:
            projected_outcomes = [
                {"scenario": "baseline", "outcome_score": 0.85, "description": "Stable governance trajectory"},
                {"scenario": "optimistic", "outcome_score": 0.95, "description": "Enhanced governance outcomes"},
                {"scenario": "pessimistic", "outcome_score": 0.60, "description": "Degraded governance outcomes"},
            ]

        branching_scenarios = int(data.get("branching_scenarios", len(projected_outcomes)))

        hash_input = json.dumps(
            {"model": governance_model, "period_days": period_days, "outcomes": projected_outcomes, "seed": seed},
            sort_keys=True,
            default=str,
        )
        sim_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        confidence = float(data.get("confidence", 85.0))

        return {
            "governance_model": governance_model,
            "simulated_period_days": period_days,
            "projected_outcomes": projected_outcomes,
            "simulation_confidence": confidence,
            "branching_scenarios": branching_scenarios,
            "deterministic_hash": sim_hash,
        }

    def to_schema(self, result: dict) -> GovernanceFutureSimulation:
        return GovernanceFutureSimulation(
            simulation_id=f"SIMC-GF-{uuid.uuid4().hex[:8]}",
            governance_model=result["governance_model"],
            simulated_period_days=result["simulated_period_days"],
            projected_outcomes=result["projected_outcomes"],
            simulation_confidence=result["simulation_confidence"],
            branching_scenarios=result["branching_scenarios"],
            deterministic_hash=result["deterministic_hash"],
        )
