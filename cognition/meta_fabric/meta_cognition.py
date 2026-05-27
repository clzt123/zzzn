"""CMF meta_cognition — Meta-cognitive graph builder for reasoning structures."""
from __future__ import annotations

import uuid
from typing import Any

from cognition.meta_fabric.schemas import MetaCognitionGraph


class MetaCognitionGraphBuilder:
    """Builds meta-cognitive graphs with self-referential loop detection and density scoring."""

    def build(self, data: dict[str, Any]) -> dict[str, Any]:
        """Construct a meta-cognition graph result from input data.

        Args:
            data: Dict with optional keys: graph_id, nodes, edges.

        Returns:
            Dict with meta-reasoning score, graph density, and supporting fields.
        """
        nodes: list[dict[str, Any]] = data.get("nodes", [])
        edges: list[dict[str, Any]] = data.get("edges", [])
        graph_id: str = data.get("graph_id", str(uuid.uuid4()))

        num_nodes = len(nodes)
        num_edges = len(edges)

        # Count self-referential loops (edges where source == target)
        self_referential_loops = sum(
            1 for e in edges if e.get("source") == e.get("target")
        )

        # Compute recursion depth from node metadata
        recursion_depth = 0
        for node in nodes:
            rd = node.get("recursion_depth", 0)
            if isinstance(rd, (int, float)) and rd > recursion_depth:
                recursion_depth = int(rd)

        # Graph density: actual / max possible edges (directed)
        if num_nodes > 1:
            max_edges = num_nodes * (num_nodes - 1)
            graph_density = num_edges / max_edges if max_edges > 0 else 0.0
        else:
            graph_density = 0.0

        # Meta-reasoning score: composite based on structure
        if num_nodes == 0:
            meta_reasoning_score = 0.0
        else:
            loop_penalty = 1.0 / (1.0 + self_referential_loops * 0.2)
            depth_factor = min(1.0, recursion_depth / 10.0)
            density_factor = graph_density
            meta_reasoning_score = round((loop_penalty * 0.4 + depth_factor * 0.35 + density_factor * 0.25), 4)

        return {
            "graph_id": graph_id,
            "nodes": nodes,
            "edges": edges,
            "recursion_depth": recursion_depth,
            "self_referential_loops": self_referential_loops,
            "meta_reasoning_score": meta_reasoning_score,
            "graph_density": round(graph_density, 4),
        }

    def to_schema(self, result: dict[str, Any]) -> MetaCognitionGraph:
        """Convert a build result dict to a MetaCognitionGraph schema object."""
        return MetaCognitionGraph(**result)
