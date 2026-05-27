"""Continuum Command Center Analyzer -- assesses interstellar command center status."""

from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import ContinuumCommandCenter


class ContinuumCommandCenterAnalyzer:
    """Analyzes continuum command center metrics including regions, status, and alert levels."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze command center data and return computed metrics.

        Args:
            data: Dict with optional keys: command_id, active_continuum_regions,
                  command_status, continuum_alert_level.

        Returns:
            Dict with computed command center metrics.
        """
        if data is None:
            data = {}

        command_id = str(data.get("command_id", f"ECCX-CCC-{uuid4().hex[:8]}"))
        active_regions = int(data.get("active_continuum_regions", 0))
        command_status = str(data.get("command_status", "STANDBY"))
        alert_level = str(data.get("continuum_alert_level", "NORMAL"))

        # Determine command status based on active regions
        if active_regions >= 50:
            _status = "FULLY_OPERATIONAL"
        elif active_regions >= 20:
            _status = "OPERATIONAL"
        elif active_regions >= 10:
            _status = "DEGRADED"
        elif active_regions >= 1:
            _status = "MINIMAL"
        else:
            _status = command_status

        # Determine alert level
        if active_regions <= 0:
            _alert = "CRITICAL"
        elif active_regions < 5:
            _alert = "ELEVATED"
        elif active_regions < 15:
            _alert = "CAUTION"
        else:
            _alert = alert_level

        # Compute a command hash for integrity
        payload = f"{command_id}:{active_regions}:{_status}:{_alert}"
        command_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "command_id": command_id,
            "active_continuum_regions": active_regions,
            "command_status": _status,
            "continuum_alert_level": _alert,
            "last_command_update": datetime.utcnow(),
            "command_hash": command_hash,
        }

    def to_schema(self, data: dict[str, Any] | None = None) -> ContinuumCommandCenter:
        """Convert analysis result dict to a ContinuumCommandCenter schema.

        Args:
            data: Raw analysis data.

        Returns:
            ContinuumCommandCenter instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "command_id": result["command_id"],
            "active_continuum_regions": result["active_continuum_regions"],
            "command_status": result["command_status"],
            "continuum_alert_level": result["continuum_alert_level"],
            "last_command_update": result["last_command_update"],
        }
        return ContinuumCommandCenter(**schema_fields)
