"""CMF recursive_reasoning — Recursive reasoning topology with cycle detection."""
from __future__ import annotations

import uuid
from typing import Any

from cognition.meta_fabric.schemas import RecursiveReasoningTopology


class RecursiveReasoningTopologyBuilder:
    """Builds recursive reasoning topologies and detects cycles in reasoning paths."""

    def build(self, data: dict[str, Any]) -> dict[str, Any]:
        """Construct a recursive reasoning topology from input data.

        Args:
            data: Dict with optional keys: topology_id, reasoning_layers, recursive_paths.

        Returns:
            Dict with cycle detection, recursion depth, and topology stability.
        """
        topology_id: str = data.get("topology_id", str(uuid.uuid4()))
        reasoning_layers: int = data.get("reasoning_layers", 0)
        raw_paths: list[list[str]] = data.get("recursive_paths", [])

        # Validate paths are list of lists
        recursive_paths: list[list[str]] = []
        for p in raw_paths:
            if isinstance(p, list):
                recursive_paths.append(p)

        # Detect cycles: a path has a cycle if any node appears more than once
        cycle_detected = False
        for path in recursive_paths:
            seen: set[str] = set()
            for node in path:
                if node in seen:
                    cycle_detected = True
                    break
                seen.add(node)
            if cycle_detected:
                break

        # Max recursion depth = longest path length or from reasoning_layers
        max_recursion_depth = reasoning_layers
        for path in recursive_paths:
            if len(path) > max_recursion_depth:
                max_recursion_depth = len(path)

        # Topology stability: higher with more layers and no cycles
        layer_score = min(1.0, reasoning_layers / 20.0)
        cycle_penalty = 0.0 if cycle_detected else 0.5
        path_variety = min(1.0, len(recursive_paths) / 10.0)
        topology_stability = round(layer_score * 0.3 + cycle_penalty + path_variety * 0.2, 4)

        return {
            "topology_id": topology_id,
            "reasoning_layers": reasoning_layers,
            "recursive_paths": recursive_paths,
            "max_recursion_depth": max_recursion_depth,
            "topology_stability": topology_stability,
            "cycle_detected": cycle_detected,
        }

    def to_schema(self, result: dict[str, Any]) -> RecursiveReasoningTopology:
        """Convert a build result dict to a RecursiveReasoningTopology schema object."""
        return RecursiveReasoningTopology(**result)
