"""Meta Intelligence Ecosystem Analyzer."""

from __future__ import annotations

import uuid
from typing import Any

from .schemas import MetaIntelligenceEcosystem


class MetaIntelligenceEcosystemAnalyzer:
    """Analyzes meta intelligence ecosystem data and computes diversity, complexity, and health scores."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze meta intelligence ecosystem data.

        Args:
            data: Optional dictionary with keys: ecosystem_id, connected_meta_intelligences,
                  intelligence_diversity_index, ecosystem_complexity.

        Returns:
            A dict containing computed metrics including meta ecosystem health.
        """
        if data is None:
            data = {}

        ecosystem_id = data.get("ecosystem_id", f"IME-ECO-{uuid.uuid4().hex[:8]}")
        connected_meta_intelligences = max(0, data.get("connected_meta_intelligences", 0))
        provided_diversity = data.get("intelligence_diversity_index", 0.0)
        provided_complexity = data.get("ecosystem_complexity", 0.0)

        # Compute intelligence diversity index based on connected intelligences
        intelligence_diversity_index = provided_diversity if provided_diversity else (
            min(1.0, connected_meta_intelligences * 0.08)
        )

        # Compute ecosystem complexity
        ecosystem_complexity = provided_complexity if provided_complexity else (
            min(1.0, connected_meta_intelligences * 0.05 + intelligence_diversity_index * 0.3)
        )

        # Compute meta ecosystem health as weighted average
        meta_ecosystem_health = round(
            (intelligence_diversity_index * 0.35)
            + (ecosystem_complexity * 0.35)
            + (min(1.0, connected_meta_intelligences / 100.0) * 0.30),
            4,
        )

        return {
            "ecosystem_id": ecosystem_id,
            "connected_meta_intelligences": connected_meta_intelligences,
            "intelligence_diversity_index": round(intelligence_diversity_index, 4),
            "ecosystem_complexity": round(ecosystem_complexity, 4),
            "meta_ecosystem_health": meta_ecosystem_health,
        }

    def to_schema(self, result: dict[str, Any]) -> MetaIntelligenceEcosystem:
        """Convert analysis result dict to a MetaIntelligenceEcosystem schema instance."""
        return MetaIntelligenceEcosystem(**result)
