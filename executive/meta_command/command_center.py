"""Meta-Civilization Command Center Analyzer — assesses meta-region command status."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from executive.meta_command.schemas import MetaCivilizationCommandCenter


class MetaCivilizationCommandCenterAnalyzer:
    """Analyzes meta-region activation and produces a command center assessment."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze command center data and return computed metrics.

        Args:
            data: Dict with optional keys: command_id, active_meta_regions,
                  command_status, meta_alert_level.

        Returns:
            Dict with computed command center metrics.
        """
        if data is None:
            data = {}

        command_id = data.get("command_id", None)
        active_meta_regions = int(data.get("active_meta_regions", 0))
        command_status = str(data.get("command_status", "STANDBY"))
        meta_alert_level = str(data.get("meta_alert_level", "GREEN"))

        # Derive command_status from data if not explicitly set
        if "active_meta_regions" in data and "command_status" not in data:
            if active_meta_regions >= 10:
                command_status = "FULLY_OPERATIONAL"
            elif active_meta_regions >= 5:
                command_status = "PARTIALLY_OPERATIONAL"
            elif active_meta_regions >= 1:
                command_status = "MINIMAL"
            else:
                command_status = "STANDBY"

        # Derive alert level from region count
        if "active_meta_regions" in data and "meta_alert_level" not in data:
            if active_meta_regions >= 50:
                meta_alert_level = "GREEN"
            elif active_meta_regions >= 20:
                meta_alert_level = "YELLOW"
            elif active_meta_regions >= 5:
                meta_alert_level = "ORANGE"
            else:
                meta_alert_level = "RED"

        result: dict[str, Any] = {
            "command_id": command_id or "EMC-CMD-0001",
            "active_meta_regions": active_meta_regions,
            "command_status": command_status,
            "meta_alert_level": meta_alert_level,
            "last_command_update": datetime.utcnow(),
        }

        if command_id is not None:
            result["command_id"] = command_id

        return result

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> MetaCivilizationCommandCenter:
        """Convert analysis result dict to a MetaCivilizationCommandCenter schema.

        Args:
            data: Raw analysis data.

        Returns:
            MetaCivilizationCommandCenter instance.
        """
        result = self.analyze(data)
        return MetaCivilizationCommandCenter(**result)
