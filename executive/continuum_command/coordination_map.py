"""Supra-Intelligence Coordination Map Builder -- maps intelligence coordination."""

from __future__ import annotations

import hashlib
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import SupraIntelligenceCoordinationMap


class SupraIntelligenceCoordinationMapBuilder:
    """Builds a supra-intelligence coordination map with sync and channel metrics."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze coordination map data and return computed metrics.

        Args:
            data: Dict with optional keys: map_id, coordinated_intelligences,
                  coordination_channels, sync_health, map_resolution.

        Returns:
            Dict with computed coordination metrics.
        """
        if data is None:
            data = {}

        map_id = str(data.get("map_id", f"ECCX-SIC-{uuid4().hex[:8]}"))
        coordinated_intels = int(data.get("coordinated_intelligences", 0))
        coordination_channels = int(data.get("coordination_channels", 0))
        sync_health = float(data.get("sync_health", 0.0))
        map_resolution = float(data.get("map_resolution", 0.0))

        # Compute sync health
        if coordinated_intels > 0:
            channels_per_intel = (
                coordination_channels / coordinated_intels if coordination_channels > 0 else 0.0
            )
            if sync_health == 0.0:
                sync_health = min(100.0, channels_per_intel * 25.0 + 25.0)
        else:
            sync_health = max(sync_health, 0.0)

        # Compute map resolution
        if coordinated_intels > 0 and map_resolution == 0.0:
            map_resolution = min(100.0, coordinated_intels * 5.0)

        sync_health = min(100.0, max(0.0, sync_health))
        map_resolution = min(100.0, max(0.0, map_resolution))

        # Compute integrity hash
        payload = (
            f"{map_id}:{coordinated_intels}:{coordination_channels}:"
            f"{sync_health:.2f}:{map_resolution:.2f}"
        )
        map_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "map_id": map_id,
            "coordinated_intelligences": coordinated_intels,
            "coordination_channels": coordination_channels,
            "sync_health": round(sync_health, 2),
            "map_resolution": round(map_resolution, 2),
            "map_hash": map_hash,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> SupraIntelligenceCoordinationMap:
        """Convert analysis result dict to a SupraIntelligenceCoordinationMap schema.

        Args:
            data: Raw analysis data.

        Returns:
            SupraIntelligenceCoordinationMap instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "map_id": result["map_id"],
            "coordinated_intelligences": result["coordinated_intelligences"],
            "coordination_channels": result["coordination_channels"],
            "sync_health": result["sync_health"],
            "map_resolution": result["map_resolution"],
        }
        return SupraIntelligenceCoordinationMap(**schema_fields)
