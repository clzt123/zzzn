"""Intelligence Biodiversity Preservation Engine."""

from __future__ import annotations

import uuid
from typing import Any

from .schemas import IntelligenceBiodiversityPreservation


class IntelligenceBiodiversityPreservationEngine:
    """Engine for preserving intelligence biodiversity with endangered type tracking."""

    def preserve(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze biodiversity preservation and compute effectiveness.

        Args:
            data: Optional dictionary with keys: preservation_id, intelligence_types,
                  biodiversity_index, endangered_types.

        Returns:
            A dict containing preservation results with computed effectiveness.
        """
        if data is None:
            data = {}

        preservation_id = data.get("preservation_id", f"IME-PRS-{uuid.uuid4().hex[:8]}")
        intelligence_types = data.get("intelligence_types", [])
        endangered_types = data.get("endangered_types", [])
        provided_index = data.get("biodiversity_index", 0.0)

        # Compute biodiversity index based on type diversity
        biodiversity_index = provided_index if provided_index else round(
            min(1.0, len(intelligence_types) * 0.15), 4
        )

        # Compute preservation effectiveness
        total_types = len(intelligence_types)
        endangered_count = len(endangered_types)
        if total_types == 0:
            preservation_effectiveness = 0.0
        else:
            protection_ratio = 1.0 - (endangered_count / total_types)
            preservation_effectiveness = round(
                (biodiversity_index * 0.5) + (protection_ratio * 0.5), 4
            )

        return {
            "preservation_id": preservation_id,
            "intelligence_types": intelligence_types,
            "biodiversity_index": biodiversity_index,
            "endangered_types": endangered_types,
            "preservation_effectiveness": preservation_effectiveness,
        }

    def to_schema(self, result: dict[str, Any]) -> IntelligenceBiodiversityPreservation:
        """Convert preservation result dict to an IntelligenceBiodiversityPreservation schema instance."""
        return IntelligenceBiodiversityPreservation(**result)
