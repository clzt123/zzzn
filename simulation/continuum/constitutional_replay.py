"""simulation/continuum/constitutional_replay — future constitutional trajectory replay"""

from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any

from simulation.continuum.schemas import PREFIX, ConstitutionalFutureReplay


class ConstitutionalFutureReplayEngine:
    """Replays future constitutional trajectories with branching factor analysis.

    Same input will ALWAYS produce the same deterministic output.
    """

    def replay(self, data: dict[str, Any] | None = None, seed: int = 42) -> dict[str, Any]:
        data = data or {}

        scenario = data.get("future_scenario", "default_interstellar_governance")
        trajectory = data.get("trajectory", [])
        branching = int(data.get("branching_factor", 1))
        fidelity = float(data.get("fidelity", 100.0))

        # Default trajectory if none provided — deterministic sequence based on seed
        if not trajectory:
            trajectory = [
                f"constitutional_phase_{i}_seed_{seed}"
                for i in range(max(1, min(branching * 3, 10)))
            ]

        # Compute deterministic hash over the trajectory
        hash_input = json.dumps(
            {"scenario": scenario, "trajectory": trajectory, "seed": seed, "branching": branching},
            sort_keys=True,
            default=str,
        )
        _trajectory_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "future_scenario": scenario,
            "constitutional_trajectory": list(trajectory),
            "branching_factor": max(1, branching),
            "future_replay_fidelity": fidelity,
            "seed": seed,
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalFutureReplay:
        return ConstitutionalFutureReplay(
            replay_id=f"{PREFIX}-CFR-{uuid.uuid4().hex[:8]}",
            future_scenario=result["future_scenario"],
            constitutional_trajectory=result["constitutional_trajectory"],
            branching_factor=result["branching_factor"],
            future_replay_fidelity=result["future_replay_fidelity"],
        )
