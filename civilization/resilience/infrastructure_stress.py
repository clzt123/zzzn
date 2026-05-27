"""CriticalInfrastructureStressTestEngine — stress-tests critical infrastructure resilience."""
from __future__ import annotations

import hashlib

from civilization.resilience.schemas import PREFIX, CriticalInfrastructureStressTest


class CriticalInfrastructureStressTestEngine:
    """Engine for stress-testing critical infrastructure under various scenarios."""

    def run(self, data: dict | None = None) -> dict:
        """Run stress test from provided data.

        Args:
            data: dict with optional keys: infrastructure_type, stress_scenario,
                  failure_threshold, current_stress_level, redundancy_available,
                  time_to_failure_hours, cascading_impact_score

        Returns:
            dict with stress test results
        """
        if data is None:
            data = {}

        infrastructure_type = data.get("infrastructure_type", "")
        stress_scenario = data.get("stress_scenario", "")
        time_to_failure_hours = data.get("time_to_failure_hours", 0)
        redundancy_available = data.get("redundancy_available", False)

        failure_threshold = data.get("failure_threshold", 0.0)
        current_stress_level = data.get("current_stress_level", 0.0)
        cascading_impact_score = data.get("cascading_impact_score", 0.0)

        # Clamp to [0, 1]
        failure_threshold = max(0.0, min(1.0, float(failure_threshold)))
        current_stress_level = max(0.0, min(1.0, float(current_stress_level)))
        cascading_impact_score = max(0.0, min(1.0, float(cascading_impact_score)))

        # Deterministic hash from data content only
        hash_content = (
            f"{infrastructure_type}|{stress_scenario}|"
            f"{failure_threshold:.4f}|{current_stress_level:.4f}|"
            f"{str(redundancy_available).lower()}|{time_to_failure_hours}|"
            f"{cascading_impact_score:.4f}"
        )
        stress_test_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "infrastructure_type": infrastructure_type,
            "stress_scenario": stress_scenario,
            "failure_threshold": failure_threshold,
            "current_stress_level": current_stress_level,
            "redundancy_available": redundancy_available,
            "time_to_failure_hours": time_to_failure_hours,
            "cascading_impact_score": cascading_impact_score,
            "stress_test_hash": stress_test_hash,
        }

    def to_schema(self, result: dict) -> CriticalInfrastructureStressTest:
        """Convert result dict to CriticalInfrastructureStressTest schema."""
        return CriticalInfrastructureStressTest(
            infrastructure_type=result.get("infrastructure_type", ""),
            stress_scenario=result.get("stress_scenario", ""),
            failure_threshold=result.get("failure_threshold", 0.0),
            current_stress_level=result.get("current_stress_level", 0.0),
            redundancy_available=result.get("redundancy_available", False),
            time_to_failure_hours=result.get("time_to_failure_hours", 0),
            cascading_impact_score=result.get("cascading_impact_score", 0.0),
            stress_test_hash=result.get("stress_test_hash", ""),
        )
