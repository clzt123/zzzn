"""CrossCulturalTrustDynamicsModeler — models trust dynamics between cultures in AI-augmented civilizations."""
from __future__ import annotations

import hashlib

from civilization.human_symbiosis.schemas import PREFIX, CrossCulturalTrustDynamics


class CrossCulturalTrustDynamicsModeler:
    """Models trust dynamics across cultural boundaries, including compatibility and cooperation."""

    VALID_TRAJECTORIES = {"STABLE", "IMPROVING", "DECLINING", "VOLATILE"}

    def run(self, data: dict | None = None) -> dict:
        """Model cross-cultural trust dynamics from provided data.

        Args:
            data: dict with optional keys: culture_a, culture_b, trust_baseline, trust_trajectory,
                  cultural_compatibility_index, conflict_resolution_effectiveness, cooperation_frequency

        Returns:
            dict with cross-cultural trust dynamics
        """
        if data is None:
            data = {}

        culture_a = data.get("culture_a", "")
        culture_b = data.get("culture_b", "")

        trust_trajectory = data.get("trust_trajectory", "STABLE")
        if trust_trajectory not in self.VALID_TRAJECTORIES:
            trust_trajectory = "STABLE"

        trust_baseline = max(0.0, min(1.0, float(data.get("trust_baseline", 0.0))))
        cultural_compatibility_index = max(0.0, min(1.0, float(data.get("cultural_compatibility_index", 0.0))))
        conflict_resolution_effectiveness = max(0.0, min(1.0, float(data.get("conflict_resolution_effectiveness", 0.0))))
        cooperation_frequency = max(0.0, min(1.0, float(data.get("cooperation_frequency", 0.0))))

        # Deterministic hash from data content
        hash_content = (
            f"{culture_a}|{culture_b}|{trust_baseline:.4f}|{trust_trajectory}|"
            f"{cultural_compatibility_index:.4f}|{conflict_resolution_effectiveness:.4f}|"
            f"{cooperation_frequency:.4f}"
        )
        dynamics_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "culture_a": culture_a,
            "culture_b": culture_b,
            "trust_baseline": round(trust_baseline, 4),
            "trust_trajectory": trust_trajectory,
            "cultural_compatibility_index": round(cultural_compatibility_index, 4),
            "conflict_resolution_effectiveness": round(conflict_resolution_effectiveness, 4),
            "cooperation_frequency": round(cooperation_frequency, 4),
            "dynamics_hash": dynamics_hash,
        }

    def to_schema(self, result: dict) -> CrossCulturalTrustDynamics:
        """Convert result dict to CrossCulturalTrustDynamics schema."""
        return CrossCulturalTrustDynamics(
            culture_a=result.get("culture_a", ""),
            culture_b=result.get("culture_b", ""),
            trust_baseline=result.get("trust_baseline", 0.0),
            trust_trajectory=result.get("trust_trajectory", "STABLE"),
            cultural_compatibility_index=result.get("cultural_compatibility_index", 0.0),
            conflict_resolution_effectiveness=result.get("conflict_resolution_effectiveness", 0.0),
            cooperation_frequency=result.get("cooperation_frequency", 0.0),
            dynamics_hash=result.get("dynamics_hash", ""),
        )
