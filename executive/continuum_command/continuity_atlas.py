"""Civilization Continuity Atlas Builder -- maps civilization continuity paths."""

from __future__ import annotations

import hashlib
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import CivilizationContinuityAtlas


class CivilizationContinuityAtlasBuilder:
    """Builds a civilization continuity atlas with mapped civilizations and continuity paths."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze continuity atlas data and return computed metrics.

        Args:
            data: Dict with optional keys: atlas_id, mapped_civilizations,
                  continuity_paths, atlas_completeness, atlas_health.

        Returns:
            Dict with computed atlas metrics.
        """
        if data is None:
            data = {}

        atlas_id = str(data.get("atlas_id", f"ECCX-CCA-{uuid4().hex[:8]}"))
        mapped_civs = int(data.get("mapped_civilizations", 0))
        continuity_paths: list[str] = list(data.get("continuity_paths", []))
        atlas_completeness = float(data.get("atlas_completeness", 0.0))
        atlas_health = float(data.get("atlas_health", 0.0))

        # Compute atlas health from mapped civilizations and paths
        if mapped_civs > 0:
            paths_per_civ = len(continuity_paths) / mapped_civs
            if atlas_completeness == 0.0:
                atlas_completeness = min(100.0, mapped_civs * 2.5)
            if atlas_health == 0.0:
                atlas_health = min(100.0, (paths_per_civ * 10.0) + 50.0)
        else:
            atlas_health = max(atlas_health, 0.0)

        atlas_completeness = min(100.0, max(0.0, atlas_completeness))
        atlas_health = min(100.0, max(0.0, atlas_health))

        # Compute integrity hash
        payload = f"{atlas_id}:{mapped_civs}:{len(continuity_paths)}:{atlas_completeness:.2f}:{atlas_health:.2f}"
        atlas_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "atlas_id": atlas_id,
            "mapped_civilizations": mapped_civs,
            "continuity_paths": continuity_paths,
            "atlas_completeness": round(atlas_completeness, 2),
            "atlas_health": round(atlas_health, 2),
            "atlas_hash": atlas_hash,
        }

    def to_schema(self, data: dict[str, Any] | None = None) -> CivilizationContinuityAtlas:
        """Convert analysis result dict to a CivilizationContinuityAtlas schema.

        Args:
            data: Raw analysis data.

        Returns:
            CivilizationContinuityAtlas instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "atlas_id": result["atlas_id"],
            "mapped_civilizations": result["mapped_civilizations"],
            "continuity_paths": result["continuity_paths"],
            "atlas_completeness": result["atlas_completeness"],
            "atlas_health": result["atlas_health"],
        }
        return CivilizationContinuityAtlas(**schema_fields)
