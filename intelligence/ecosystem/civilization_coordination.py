"""Civilization Coordination Engine."""

from __future__ import annotations

from typing import Any

from .schemas import CivilizationCoordination


class CivilizationCoordinationEngine:
    """Engine for coordinating across civilization-scale entities."""

    def coordinate(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Coordinate across entities and compute coordination health.

        Args:
            data: Optional dictionary with keys: coordination_id, coordinating_entities,
                  coordination_protocol, sync_latency_ms, conflict_resolution_rate.

        Returns:
            A dict containing coordination results with computed health score.
        """
        if data is None:
            data = {}

        coordination_id = data.get("coordination_id", "CRD-00000000")
        coordinating_entities = data.get("coordinating_entities", 0)
        coordination_protocol = data.get("coordination_protocol", "")
        sync_latency_ms = data.get("sync_latency_ms", 0.0)
        conflict_resolution_rate = data.get("conflict_resolution_rate", 0.0)

        # Compute coordination health: scaled by entity count and penalized by latency
        entity_factor = min(1.0, coordinating_entities / 10.0)
        latency_penalty = sync_latency_ms / 1000.0
        health = entity_factor * 0.4 + conflict_resolution_rate * 0.4 - latency_penalty * 0.2
        coordination_health = max(0.0, min(1.0, health))

        return {
            "coordination_id": coordination_id,
            "coordinating_entities": coordinating_entities,
            "coordination_protocol": coordination_protocol,
            "sync_latency_ms": sync_latency_ms,
            "coordination_health": round(coordination_health, 4),
            "conflict_resolution_rate": conflict_resolution_rate,
        }

    def to_schema(self, result: dict[str, Any]) -> CivilizationCoordination:
        """Convert coordination result dict to a CivilizationCoordination schema instance."""
        return CivilizationCoordination(**result)
