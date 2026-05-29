"""executive/operational_command/value_heatmap â?business value heatmap component"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any, Dict

from operations.executive.operational_command.schemas import BusinessValueHeatmap


class BusinessValueHeatmapper:
    """Generates the business value heatmap."""

    def run(self, data: Any | None = None) -> dict:
        payload = data if isinstance(data, dict) else {}
        value_zones = payload.get("value_zones", [])
        heatmap_intensity = max(0.0, min(1.0, float(payload.get("heatmap_intensity", 1.0))))
        value_distribution = max(0.0, min(1.0, float(payload.get("value_distribution", 1.0))))
        tenant_id = payload.get("tenant_id", "default")

        raw = f"{','.join(value_zones)}:{heatmap_intensity}:{value_distribution}:{tenant_id}"
        heatmap_hash = hashlib.sha256(raw.encode()).hexdigest()

        heatmap_id = f"EOC-BV-{uuid.uuid4().hex[:8]}"

        return {
            "heatmap_id": heatmap_id,
            "value_zones": list(value_zones),
            "heatmap_intensity": heatmap_intensity,
            "value_distribution": value_distribution,
            "heatmap_hash": heatmap_hash,
            "tenant_id": tenant_id,
        }

    def to_schema(self, result: dict) -> BusinessValueHeatmap:
        return BusinessValueHeatmap(**result)
