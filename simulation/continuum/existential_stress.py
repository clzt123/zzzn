"""simulation/continuum/existential_stress — existential stress testing with breaking point detection"""

from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any

from simulation.continuum.schemas import PREFIX, ExistentialStressTest


class ExistentialStressTester:
    """Applies existential stress scenarios and detects breaking points in the continuum."""

    def test(self, data: dict[str, Any] | None = None, seed: int = 42) -> dict[str, Any]:
        data = data or {}

        scenarios = list(data.get("stress_scenarios", []))
        if not scenarios:
            scenarios = [
                "gamma_ray_burst",
                "hostile_alien_contact",
                "supernova_proximity",
                "resource_exhaustion",
                "technological_singularity_crisis",
            ]

        # Deterministic stress response computation
        recovery = float(data.get("recovery_potential", 0.0))
        if recovery == 0.0:
            # Compute recovery deterministically from scenarios + seed
            scenario_key = json.dumps(
                {"scenarios": scenarios, "seed": seed}, sort_keys=True
            )
            scenario_hash_int = int(
                hashlib.sha256(scenario_key.encode("utf-8")).hexdigest()[:8], 16
            )
            recovery = 0.3 + (scenario_hash_int % 7000) / 10000.0  # 0.3 to 1.0

        # Breaking point detection: if more than 5 stress factors, threshold earlier
        breaking_point = len(scenarios) > 5

        # Stress resilience: weighted by recovery potential
        stress_resilience = min(100.0, recovery * 100.0)

        return {
            "stress_scenarios": scenarios,
            "breaking_point_detected": breaking_point,
            "recovery_potential": round(recovery, 6),
            "stress_resilience": round(stress_resilience, 2),
            "seed": seed,
        }

    def to_schema(self, result: dict[str, Any]) -> ExistentialStressTest:
        return ExistentialStressTest(
            stress_id=f"{PREFIX}-EST-{uuid.uuid4().hex[:8]}",
            stress_scenarios=result["stress_scenarios"],
            breaking_point_detected=result["breaking_point_detected"],
            recovery_potential=result["recovery_potential"],
            stress_resilience=result["stress_resilience"],
        )
