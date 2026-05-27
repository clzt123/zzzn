"""cognitive/policy/propagation_simulator — policy propagation simulation across regions"""

from __future__ import annotations

import uuid
from collections import deque

from cognitive.policy.schemas import PolicyPropagationSimulation


class PropagationSimulator:
    """Simulates how a policy change propagates through dependent regions and policies."""

    def simulate(
        self,
        source_policy: str = "",
        dependency_graph: dict[str, list[str]] | None = None,
        region_weights: dict[str, float] | None = None,
    ) -> dict:
        dependency_graph = dependency_graph or {}
        region_weights = region_weights or {}

        if not source_policy or source_policy not in dependency_graph:
            return {
                "source_policy": source_policy,
                "affected_regions": [],
                "propagation_path": [],
                "estimated_impact_score": 0.0,
                "propagation_depth": 0,
            }

        # BFS to find all affected nodes
        visited: set[str] = set()
        queue: deque[tuple[str, int, list[str]]] = deque()
        queue.append((source_policy, 0, [source_policy]))
        visited.add(source_policy)

        affected_regions: list[str] = []
        paths: list[list[str]] = []
        max_depth = 0

        while queue:
            node, depth, path = queue.popleft()
            max_depth = max(max_depth, depth)
            paths.append(path)

            if node in region_weights:
                affected_regions.append(node)

            for neighbor in dependency_graph.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, depth + 1, path + [neighbor]))

        # Calculate impact score based on depth and affected regions
        total_weight = sum(region_weights.get(r, 0.0) for r in affected_regions)
        impact_score = min(100.0, (total_weight * 0.6 + max_depth * 10.0))

        return {
            "source_policy": source_policy,
            "affected_regions": affected_regions if affected_regions else list(visited - {source_policy}),
            "propagation_path": paths,
            "estimated_impact_score": round(impact_score, 2),
            "propagation_depth": max_depth,
        }

    def to_schema(self, result: dict) -> PolicyPropagationSimulation:
        return PolicyPropagationSimulation(
            simulation_id=f"CP-PROP-{uuid.uuid4().hex[:8]}",
            source_policy=result["source_policy"],
            affected_regions=result["affected_regions"],
            propagation_path=result["propagation_path"],
            estimated_impact_score=result["estimated_impact_score"],
            propagation_depth=result["propagation_depth"],
        )
