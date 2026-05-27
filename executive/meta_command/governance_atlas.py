"""Transcendent Governance Atlas Builder — maps meta-civilizations and transcendence paths."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from executive.meta_command.schemas import TranscendentGovernanceAtlas


class TranscendentGovernanceAtlasBuilder:
    """Builds an atlas of transcendent governance structures across meta-civilizations."""

    def build(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Build governance atlas data and return computed metrics.

        Args:
            data: Dict with optional keys: atlas_id, mapped_meta_civilizations,
                  transcendence_paths, atlas_completeness, atlas_coverage_score.

        Returns:
            Dict with computed atlas metrics.
        """
        if data is None:
            data = {}

        atlas_id = data.get("atlas_id", None)
        mapped_meta_civilizations = int(data.get("mapped_meta_civilizations", 0))
        transcendence_paths: list[str] = list(data.get("transcendence_paths", []))
        atlas_completeness = float(data.get("atlas_completeness", 0.0))
        atlas_coverage_score = float(data.get("atlas_coverage_score", 0.0))

        # Auto-compute completeness based on mapped civilizations and paths
        if "mapped_meta_civilizations" in data:
            max_expected = 100
            atlas_completeness = min(100.0, (mapped_meta_civilizations / max_expected) * 100.0)

        # Auto-compute coverage score from paths count
        if "transcendence_paths" in data:
            raw_score = len(transcendence_paths) * 10.0
            atlas_coverage_score = min(100.0, raw_score)

        return {
            "atlas_id": atlas_id or "EMC-ATL-0001",
            "mapped_meta_civilizations": mapped_meta_civilizations,
            "transcendence_paths": transcendence_paths,
            "atlas_completeness": round(atlas_completeness, 2),
            "atlas_coverage_score": round(atlas_coverage_score, 2),
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> TranscendentGovernanceAtlas:
        """Convert build result dict to a TranscendentGovernanceAtlas schema.

        Args:
            data: Raw build data.

        Returns:
            TranscendentGovernanceAtlas instance.
        """
        result = self.build(data)
        return TranscendentGovernanceAtlas(**result)
