"""BlackSwanPropagationForecaster — forecasts black swan event propagation and impact."""
from __future__ import annotations

import hashlib

from civilization.resilience.schemas import PREFIX, BlackSwanPropagationForecast


class BlackSwanPropagationForecaster:
    """Forecasts propagation paths and impacts of black swan events."""

    def run(self, data: dict | None = None) -> dict:
        """Forecast black swan propagation from provided data.

        Args:
            data: dict with optional keys: event_type, origin_region, propagation_paths,
                  estimated_probability, impact_magnitude, cascade_depth,
                  detection_lead_time_days, affected_systems

        Returns:
            dict with forecast metrics
        """
        if data is None:
            data = {}

        event_type = data.get("event_type", "")
        origin_region = data.get("origin_region", "")
        propagation_paths = data.get("propagation_paths", [])
        cascade_depth = data.get("cascade_depth", 0)
        detection_lead_time_days = data.get("detection_lead_time_days", 0)
        affected_systems = data.get("affected_systems", [])

        estimated_probability = data.get("estimated_probability", 0.0)
        impact_magnitude = data.get("impact_magnitude", 0.0)

        # Clamp to [0, 1]
        estimated_probability = max(0.0, min(1.0, float(estimated_probability)))
        impact_magnitude = max(0.0, min(1.0, float(impact_magnitude)))

        # Deterministic hash from data content only
        hash_content = (
            f"{event_type}|{origin_region}|"
            f"{'|'.join(sorted(propagation_paths))}|"
            f"{estimated_probability:.4f}|{impact_magnitude:.4f}|"
            f"{cascade_depth}|{detection_lead_time_days}|"
            f"{'|'.join(sorted(affected_systems))}"
        )
        forecast_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "event_type": event_type,
            "origin_region": origin_region,
            "propagation_paths": propagation_paths,
            "estimated_probability": estimated_probability,
            "impact_magnitude": impact_magnitude,
            "cascade_depth": cascade_depth,
            "detection_lead_time_days": detection_lead_time_days,
            "affected_systems": affected_systems,
            "forecast_hash": forecast_hash,
        }

    def to_schema(self, result: dict) -> BlackSwanPropagationForecast:
        """Convert result dict to BlackSwanPropagationForecast schema."""
        return BlackSwanPropagationForecast(
            event_type=result.get("event_type", ""),
            origin_region=result.get("origin_region", ""),
            propagation_paths=result.get("propagation_paths", []),
            estimated_probability=result.get("estimated_probability", 0.0),
            impact_magnitude=result.get("impact_magnitude", 0.0),
            cascade_depth=result.get("cascade_depth", 0),
            detection_lead_time_days=result.get("detection_lead_time_days", 0),
            affected_systems=result.get("affected_systems", []),
            forecast_hash=result.get("forecast_hash", ""),
        )
