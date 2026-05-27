"""Federated Intelligence Ecology Analyzer."""

from __future__ import annotations

from typing import Any

from .schemas import FederatedIntelligenceEcology


class FederatedIntelligenceEcologyAnalyzer:
    """Analyzes federated intelligence ecology data and produces diversity and health scores."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze federated ecology data.

        Args:
            data: Optional dictionary with keys: ecology_id, federated_entities,
                  cross_entity_flow_rate, tenant_isolation_pct.

        Returns:
            A dict containing computed metrics including diversity index and ecological health.
        """
        if data is None:
            data = {}

        ecology_id = data.get("ecology_id", "ECO-00000000")
        federated_entities = data.get("federated_entities", 1)
        cross_entity_flow_rate = data.get("cross_entity_flow_rate", 0.0)
        tenant_isolation_pct = data.get("tenant_isolation_pct", 0.0)

        # Compute intelligence diversity index based on entity count and flow rate
        intelligence_diversity_index = min(
            1.0,
            (federated_entities * 0.1) * (1.0 + cross_entity_flow_rate) / 2.0,
        )

        # Compute ecological health as weighted average
        ecological_health = (
            (intelligence_diversity_index * 0.4)
            + (cross_entity_flow_rate * 0.3)
            + (tenant_isolation_pct * 0.3)
        )

        return {
            "ecology_id": ecology_id,
            "federated_entities": federated_entities,
            "intelligence_diversity_index": round(intelligence_diversity_index, 4),
            "cross_entity_flow_rate": cross_entity_flow_rate,
            "ecological_health": round(ecological_health, 4),
            "tenant_isolation_pct": tenant_isolation_pct,
        }

    def to_schema(self, result: dict[str, Any]) -> FederatedIntelligenceEcology:
        """Convert analysis result dict to a FederatedIntelligenceEcology schema instance."""
        return FederatedIntelligenceEcology(**result)
