"""ai_network/capability_orchestration — capability-weighted routing"""

from __future__ import annotations

import uuid

from ai_network.schemas import CapabilityAwareOrchestration


class CapabilityAwareOrchestrator:
    """Orchestrates routing based on vendor capability scores."""

    def __init__(self) -> None:
        self._vendor_capabilities: dict[str, dict[str, float]] = {}

    def register_capability(self, vendor: str, capability: str, score: float) -> None:
        self._vendor_capabilities.setdefault(vendor, {})[capability] = score

    def orchestrate(
        self,
        requirement: str,
        required_capability: str,
    ) -> CapabilityAwareOrchestration:
        capable: list[tuple[str, float]] = []
        for vendor, caps in self._vendor_capabilities.items():
            score = caps.get(required_capability, 0.0)
            if score > 0:
                capable.append((vendor, score))

        capable.sort(key=lambda x: -x[1])
        selected = capable[0][0] if capable else ""
        reason = (
            f"Selected {selected} for {required_capability} with score {capable[0][1]:.2f}"
            if capable
            else "No capable vendor found"
        )

        return CapabilityAwareOrchestration(
            orchestration_id=f"cao-{uuid.uuid4().hex[:8]}",
            requirement=requirement,
            required_capability=required_capability,
            capable_vendors=[v for v, _ in capable],
            selected_vendor=selected,
            selection_reason=reason,
            capability_scores={v: s for v, s in capable},
        )

    def best_vendor(self, capability: str) -> str | None:
        best = None
        best_score = -1.0
        for vendor, caps in self._vendor_capabilities.items():
            score = caps.get(capability, 0.0)
            if score > best_score:
                best_score = score
                best = vendor
        return best
