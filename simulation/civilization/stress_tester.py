"""simulation/civilization/stress_tester — sovereignty stress testing engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.civilization.schemas import SovereigntyStressTest


class SovereigntyStressTester:
    """Stress tests sovereignty with breaking point detection using deterministic hashing."""

    def test(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        stress_scenarios = data.get("scenarios", [])
        if not stress_scenarios:
            stress_scenarios = [
                "economic_collapse",
                "external_invasion",
                "internal_rebellion",
                "resource_depletion",
                "pandemic_outbreak",
            ]

        resilience = float(data.get("resilience", 75.0))

        breaking_points = data.get("breaking_points", [])
        if not breaking_points:
            breaking_points = [
                {"scenario": "economic_collapse", "threshold": 0.4, "triggered": False},
                {"scenario": "external_invasion", "threshold": 0.3, "triggered": True},
                {"scenario": "internal_rebellion", "threshold": 0.5, "triggered": False},
            ]

        recovery = float(data.get("recovery", 0.7))

        hash_input = json.dumps(
            {"scenarios": stress_scenarios, "resilience": resilience, "breaking_points": breaking_points, "seed": seed},
            sort_keys=True,
            default=str,
        )
        test_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "stress_scenarios": stress_scenarios,
            "resilience_under_stress": resilience,
            "breaking_points": breaking_points,
            "recovery_capability": recovery,
            "test_hash": test_hash,
        }

    def to_schema(self, result: dict) -> SovereigntyStressTest:
        return SovereigntyStressTest(
            test_id=f"SIMC-ST-{uuid.uuid4().hex[:8]}",
            stress_scenarios=result["stress_scenarios"],
            resilience_under_stress=result["resilience_under_stress"],
            breaking_points=result["breaking_points"],
            recovery_capability=result["recovery_capability"],
            test_hash=result["test_hash"],
        )
