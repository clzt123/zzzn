"""executive/operational_command/command_center â?operational command center component"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any, Dict

from operations.executive.operational_command.schemas import LiveOperationalCommandCenter


class OperationalCommandCenter:
    """Assesses live operational command center status."""

    def run(self, data: Any | None = None) -> dict:
        payload = data if isinstance(data, dict) else {}
        live_status = payload.get("live_status", "OPERATIONAL")
        active_alerts = max(0, int(payload.get("active_alerts", 0)))
        operational_uptime_pct = max(0.0, min(1.0, float(payload.get("operational_uptime_pct", 1.0))))
        monitored_factories = payload.get("monitored_factories", [])

        raw = f"{live_status}:{active_alerts}:{operational_uptime_pct}:{','.join(monitored_factories)}"
        command_center_hash = hashlib.sha256(raw.encode()).hexdigest()

        command_id = f"EOC-LC-{uuid.uuid4().hex[:8]}"

        return {
            "command_id": command_id,
            "live_status": live_status,
            "active_alerts": active_alerts,
            "command_center_hash": command_center_hash,
            "operational_uptime_pct": operational_uptime_pct,
            "monitored_factories": list(monitored_factories),
        }

    def to_schema(self, result: dict) -> LiveOperationalCommandCenter:
        return LiveOperationalCommandCenter(**result)
