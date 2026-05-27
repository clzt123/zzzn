from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    EcosystemAdaptiveBalancing,
)


class EcosystemAdaptiveBalancingEngine:
    """Executes adaptive balancing across the intelligence ecosystem."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data or {}

    def process(self) -> dict[str, Any]:
        triggers = self.data.get("adaptation_triggers", [])
        if not isinstance(triggers, list):
            triggers = []
        actions = self.data.get("balancing_actions", 0)
        if not isinstance(actions, int) or actions < 0:
            actions = 0
        success_rate = self.data.get("adaptation_success_rate", 100.0)
        if not isinstance(success_rate, (int, float)):
            success_rate = 100.0

        success_rate = max(0.0, min(100.0, success_rate))
        trigger_penalty = len(triggers) * 2.0
        homeostasis = max(0.0, min(100.0, success_rate - trigger_penalty + actions * 0.5))

        return {
            "balancing_id": self.data.get(
                "balancing_id",
                f"{PREFIX}-BAL-{uuid.uuid4().hex[:8]}",
            ),
            "adaptation_triggers": triggers,
            "balancing_actions": actions,
            "adaptation_success_rate": round(success_rate, 4),
            "homeostasis_index": round(min(100.0, max(0.0, homeostasis)), 4),
        }

    def to_schema(self, result: dict[str, Any]) -> EcosystemAdaptiveBalancing:
        return EcosystemAdaptiveBalancing(
            balancing_id=result["balancing_id"],
            adaptation_triggers=result["adaptation_triggers"],
            balancing_actions=result["balancing_actions"],
            adaptation_success_rate=result["adaptation_success_rate"],
            homeostasis_index=result["homeostasis_index"],
        )
