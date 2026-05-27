"""TransGenerationalGovernanceContinuityTracker — tracks governance continuity across generations."""
from __future__ import annotations

import hashlib

from civilization.resilience.schemas import PREFIX, TransGenerationalGovernanceContinuity


class TransGenerationalGovernanceContinuityTracker:
    """Tracks governance continuity, policy preservation, and succession stability across generations."""

    def run(self, data: dict | None = None) -> dict:
        """Track trans-generational governance continuity from provided data.

        Args:
            data: dict with optional keys: governance_lineage, generation_count,
                  continuity_score, policy_preservation_rate,
                  institutional_memory_depth_years, succession_stability,
                  constitutional_amendments_preserved

        Returns:
            dict with continuity metrics
        """
        if data is None:
            data = {}

        governance_lineage = data.get("governance_lineage", [])
        generation_count = data.get("generation_count", 0)
        institutional_memory_depth_years = data.get("institutional_memory_depth_years", 0)
        constitutional_amendments_preserved = data.get("constitutional_amendments_preserved", 0)

        continuity_score = data.get("continuity_score", 0.0)
        policy_preservation_rate = data.get("policy_preservation_rate", 0.0)
        succession_stability = data.get("succession_stability", 0.0)

        # Clamp to [0, 1]
        continuity_score = max(0.0, min(1.0, float(continuity_score)))
        policy_preservation_rate = max(0.0, min(1.0, float(policy_preservation_rate)))
        succession_stability = max(0.0, min(1.0, float(succession_stability)))

        # Deterministic hash from data content only
        hash_content = (
            f"{'|'.join(str(x) for x in governance_lineage)}|"
            f"{generation_count}|"
            f"{continuity_score:.4f}|{policy_preservation_rate:.4f}|"
            f"{institutional_memory_depth_years}|{succession_stability:.4f}|"
            f"{constitutional_amendments_preserved}"
        )
        continuity_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "governance_lineage": governance_lineage,
            "generation_count": generation_count,
            "continuity_score": continuity_score,
            "policy_preservation_rate": policy_preservation_rate,
            "institutional_memory_depth_years": institutional_memory_depth_years,
            "succession_stability": succession_stability,
            "constitutional_amendments_preserved": constitutional_amendments_preserved,
            "continuity_hash": continuity_hash,
        }

    def to_schema(self, result: dict) -> TransGenerationalGovernanceContinuity:
        """Convert result dict to TransGenerationalGovernanceContinuity schema."""
        return TransGenerationalGovernanceContinuity(
            governance_lineage=result.get("governance_lineage", []),
            generation_count=result.get("generation_count", 0),
            continuity_score=result.get("continuity_score", 0.0),
            policy_preservation_rate=result.get("policy_preservation_rate", 0.0),
            institutional_memory_depth_years=result.get("institutional_memory_depth_years", 0),
            succession_stability=result.get("succession_stability", 0.0),
            constitutional_amendments_preserved=result.get("constitutional_amendments_preserved", 0),
            continuity_hash=result.get("continuity_hash", ""),
        )
