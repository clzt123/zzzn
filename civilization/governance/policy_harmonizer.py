"""PolicyHarmonizationEngine — harmonizes conflicting policies."""
from __future__ import annotations

import hashlib
import uuid

from civilization.governance.schemas import PREFIX, PolicyHarmonization


class PolicyHarmonizationEngine:
    """Engine for harmonizing conflicting policies across regions."""

    def harmonize(self, data: dict) -> dict:
        """Harmonize a set of source policies into a unified policy.

        Args:
            data: dict with optional keys: policies

        Returns:
            dict with harmonization results
        """
        policies = data.get("policies", ["Policy A: Open Data", "Policy B: Restricted Data"])

        harmonized_content = " | ".join(policies)
        harmonized = f"HARMONIZED({harmonized_content})"
        conflict_resolved = len(policies) > 1
        score = min(100.0, len(policies) * 40.0)

        return {
            "harmonization_id": f"{PREFIX}-HARMON-{uuid.uuid4().hex[:8]}",
            "source_policies": policies,
            "harmonized_policy": harmonized,
            "conflict_resolved": conflict_resolved,
            "harmonization_score": round(score, 2),
        }

    def to_schema(self, result: dict) -> PolicyHarmonization:
        """Convert harmonization result dictionary to a PolicyHarmonization schema object."""
        return PolicyHarmonization(
            harmonization_id=result.get("harmonization_id", f"{PREFIX}-HARMON-{uuid.uuid4().hex[:8]}"),
            source_policies=result.get("source_policies", []),
            harmonized_policy=result.get("harmonized_policy", ""),
            conflict_resolved=result.get("conflict_resolved", False),
            harmonization_score=result.get("harmonization_score", 0.0),
        )
