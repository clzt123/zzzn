"""CivilizationalStabilityIndexCalculator — computes composite civilization stability indices."""
from __future__ import annotations

import hashlib

from civilization.resilience.schemas import PREFIX, CivilizationalStabilityIndex


class CivilizationalStabilityIndexCalculator:
    """Calculates comprehensive civilizational stability across multiple dimensions."""

    def run(self, data: dict | None = None) -> dict:
        """Calculate stability index from provided data.

        Args:
            data: dict with optional keys: civilization_identifier, political_stability,
                  economic_stability, social_cohesion, institutional_resilience,
                  environmental_stress

        Returns:
            dict with stability index metrics
        """
        if data is None:
            data = {}

        civilization_identifier = data.get("civilization_identifier", "")

        political_stability = data.get("political_stability", 0.0)
        economic_stability = data.get("economic_stability", 0.0)
        social_cohesion = data.get("social_cohesion", 0.0)
        institutional_resilience = data.get("institutional_resilience", 0.0)
        environmental_stress = data.get("environmental_stress", 0.0)

        # Clamp to [0, 1]
        political_stability = max(0.0, min(1.0, float(political_stability)))
        economic_stability = max(0.0, min(1.0, float(economic_stability)))
        social_cohesion = max(0.0, min(1.0, float(social_cohesion)))
        institutional_resilience = max(0.0, min(1.0, float(institutional_resilience)))
        environmental_stress = max(0.0, min(1.0, float(environmental_stress)))

        # Composite index: average of positive dimensions, minus environmental stress
        composite_stability_index = round(
            (political_stability + economic_stability + social_cohesion
             + institutional_resilience + (1.0 - environmental_stress)) / 5.0, 4
        )
        composite_stability_index = max(0.0, min(1.0, composite_stability_index))

        # Deterministic hash from data content only
        hash_content = (
            f"{civilization_identifier}|"
            f"{political_stability:.4f}|{economic_stability:.4f}|"
            f"{social_cohesion:.4f}|{institutional_resilience:.4f}|"
            f"{environmental_stress:.4f}"
        )
        stability_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "civilization_identifier": civilization_identifier,
            "political_stability": political_stability,
            "economic_stability": economic_stability,
            "social_cohesion": social_cohesion,
            "institutional_resilience": institutional_resilience,
            "environmental_stress": environmental_stress,
            "composite_stability_index": composite_stability_index,
            "stability_hash": stability_hash,
        }

    def to_schema(self, result: dict) -> CivilizationalStabilityIndex:
        """Convert result dict to CivilizationalStabilityIndex schema."""
        return CivilizationalStabilityIndex(
            civilization_identifier=result.get("civilization_identifier", ""),
            political_stability=result.get("political_stability", 0.0),
            economic_stability=result.get("economic_stability", 0.0),
            social_cohesion=result.get("social_cohesion", 0.0),
            institutional_resilience=result.get("institutional_resilience", 0.0),
            environmental_stress=result.get("environmental_stress", 0.0),
            composite_stability_index=result.get("composite_stability_index", 0.0),
            stability_hash=result.get("stability_hash", ""),
        )
