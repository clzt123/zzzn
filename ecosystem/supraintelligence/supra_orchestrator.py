from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    SupraIntelligenceOrchestration,
)


class SupraIntelligenceOrchestrationEngine:
    """Processes supra-intelligence orchestration data for multi-ecosystem coordination."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data or {}

    def process(self) -> dict[str, Any]:
        ecosystems = self.data.get("connected_ecosystems", [])
        if not isinstance(ecosystems, list):
            ecosystems = []
        layers = self.data.get("orchestration_layers", 1)
        if not isinstance(layers, int) or layers < 1:
            layers = 1
        flow_rate = self.data.get("intelligence_flow_rate", 0.0)
        if not isinstance(flow_rate, (int, float)):
            flow_rate = 0.0

        eco_count = len(ecosystems)
        health = min(100.0, 100.0 * (min(flow_rate / 10.0, 1.0) if eco_count > 0 else 0.5))
        computed_flow = flow_rate * (layers / max(eco_count, 1))

        return {
            "orchestration_id": self.data.get(
                "orchestration_id",
                f"{PREFIX}-ORCH-{uuid.uuid4().hex[:8]}",
            ),
            "connected_ecosystems": ecosystems,
            "orchestration_layers": layers,
            "intelligence_flow_rate": round(computed_flow, 4),
            "orchestration_health": round(health, 4),
        }

    def to_schema(self, result: dict[str, Any]) -> SupraIntelligenceOrchestration:
        return SupraIntelligenceOrchestration(
            orchestration_id=result["orchestration_id"],
            connected_ecosystems=result["connected_ecosystems"],
            orchestration_layers=result["orchestration_layers"],
            intelligence_flow_rate=result["intelligence_flow_rate"],
            orchestration_health=result["orchestration_health"],
        )
