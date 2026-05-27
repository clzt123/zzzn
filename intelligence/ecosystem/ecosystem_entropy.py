"""Ecosystem Entropy Monitor."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from .schemas import EcosystemEntropy


class EcosystemEntropyMonitor:
    """Monitors ecosystem entropy levels and detects trends."""

    def monitor(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Monitor entropy data and detect trends.

        Args:
            data: Optional dictionary with keys: entropy_id, entropy_level,
                  contributing_factors, mitigation_actions.

        Returns:
            A dict containing the entropy monitoring result with trend detection.
        """
        if data is None:
            data = {}

        entropy_id = data.get("entropy_id", "ENT-00000000")
        entropy_level = data.get("entropy_level", 0.0)
        contributing_factors = data.get("contributing_factors", [])
        mitigation_actions = data.get("mitigation_actions", [])

        # Detect entropy trend based on level
        if entropy_level <= 0.3:
            entropy_trend = "decreasing"
        elif entropy_level <= 0.6:
            entropy_trend = "stable"
        else:
            entropy_trend = "increasing"

        return {
            "entropy_id": entropy_id,
            "entropy_level": entropy_level,
            "entropy_trend": entropy_trend,
            "contributing_factors": contributing_factors,
            "mitigation_actions": mitigation_actions,
            "monitored_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict[str, Any]) -> EcosystemEntropy:
        """Convert monitoring result dict to an EcosystemEntropy schema instance."""
        return EcosystemEntropy(**result)
