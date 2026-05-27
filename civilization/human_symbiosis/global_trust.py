"""GlobalOperationalTrustModeler — models global operational trust dynamics at population scale."""
from __future__ import annotations

import hashlib

from civilization.human_symbiosis.schemas import PREFIX, GlobalOperationalTrustModel


class GlobalOperationalTrustModeler:
    """Models trust dynamics across global operational contexts and population segments."""

    def run(self, data: dict | None = None) -> dict:
        """Model global operational trust from provided data.

        Args:
            data: dict with optional keys: trust_domain, population_segment, trust_index,
                  trust_velocity, trust_volatility, erosion_events_detected, trust_restoration_capacity

        Returns:
            dict with trust metrics
        """
        if data is None:
            data = {}

        trust_domain = data.get("trust_domain", "")
        population_segment = data.get("population_segment", "")
        trust_velocity = float(data.get("trust_velocity", 0.0))
        erosion_events_detected = max(0, int(data.get("erosion_events_detected", 0)))

        trust_index = max(0.0, min(1.0, float(data.get("trust_index", 0.0))))
        trust_volatility = max(0.0, min(1.0, float(data.get("trust_volatility", 0.0))))
        trust_restoration_capacity = max(0.0, min(1.0, float(data.get("trust_restoration_capacity", 0.0))))

        # Deterministic hash from data content
        hash_content = (
            f"{trust_domain}|{population_segment}|{trust_index:.4f}|"
            f"{trust_velocity:.4f}|{trust_volatility:.4f}|{erosion_events_detected}|"
            f"{trust_restoration_capacity:.4f}"
        )
        trust_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "trust_domain": trust_domain,
            "population_segment": population_segment,
            "trust_index": round(trust_index, 4),
            "trust_velocity": round(trust_velocity, 4),
            "trust_volatility": round(trust_volatility, 4),
            "erosion_events_detected": erosion_events_detected,
            "trust_restoration_capacity": round(trust_restoration_capacity, 4),
            "trust_hash": trust_hash,
        }

    def to_schema(self, result: dict) -> GlobalOperationalTrustModel:
        """Convert result dict to GlobalOperationalTrustModel schema."""
        return GlobalOperationalTrustModel(
            trust_domain=result.get("trust_domain", ""),
            population_segment=result.get("population_segment", ""),
            trust_index=result.get("trust_index", 0.0),
            trust_velocity=result.get("trust_velocity", 0.0),
            trust_volatility=result.get("trust_volatility", 0.0),
            erosion_events_detected=result.get("erosion_events_detected", 0),
            trust_restoration_capacity=result.get("trust_restoration_capacity", 0.0),
            trust_hash=result.get("trust_hash", ""),
        )
