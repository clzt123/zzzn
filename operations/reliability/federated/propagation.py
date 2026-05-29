"""propagation â?failure propagation risk analysis"""

from __future__ import annotations

from collections import deque

from operations.reliability.federated.schemas import PropagationRisk


class PropagationRiskAnalyzer:
    """Analyzes the risk of failures propagating from one region to others."""

    def analyze(
        self,
        source_region: str,
        dependency_graph: dict[str, list[str]],
        failure_prob: float = 0.0,
    ) -> PropagationRisk:
        at_risk_regions: list[str] = []
        visited: set[str] = {source_region}
        queue: deque[str] = deque()

        # Initialize queue with direct dependents of source
        if source_region in dependency_graph:
            for neighbor in dependency_graph[source_region]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
                    at_risk_regions.append(neighbor)

        # BFS traversal to find all reachable regions
        while queue:
            current = queue.popleft()
            if current in dependency_graph:
                for neighbor in dependency_graph[current]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)
                        at_risk_regions.append(neighbor)

        # Propagation probability decays with distance
        propagation_probability = failure_prob if at_risk_regions else 0.0
        propagation_probability = max(0.0, min(1.0, propagation_probability))

        return PropagationRisk(
            source_region=source_region,
            at_risk_regions=at_risk_regions,
            propagation_probability=round(propagation_probability, 4),
            dependency_graph=dependency_graph,
            estimated_impact_scope=len(at_risk_regions),
        )

    @staticmethod
    def estimate_impact(propagation: PropagationRisk) -> int:
        return len(propagation.at_risk_regions)
