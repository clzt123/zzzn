"""ai_network/routing_explanation — explainable routing decisions"""

from __future__ import annotations

import uuid

from ai_network.schemas import RoutingExplanation


class RoutingExplainer:
    """Generates explanations for routing decisions."""

    def explain(
        self,
        route_id: str,
        decision_factors: dict[str, float],
    ) -> RoutingExplanation:
        if not decision_factors:
            return RoutingExplanation(
                explanation_id=f"re-{uuid.uuid4().hex[:8]}",
                route_id=route_id,
            )

        primary = max(decision_factors, key=decision_factors.get)
        factor_labels: dict[str, str] = {
            "latency": "lowest latency",
            "cost": "lowest cost",
            "capability": "best capability match",
            "availability": "highest availability",
            "region": "closest region",
        }

        readable = f"Routed based on {factor_labels.get(primary, primary)}"
        conf = decision_factors.get(primary, 0.5)

        return RoutingExplanation(
            explanation_id=f"re-{uuid.uuid4().hex[:8]}",
            route_id=route_id,
            decision_factors=decision_factors,
            primary_factor=primary,
            readable_explanation=readable,
            confidence=round(min(1.0, conf), 4),
        )
