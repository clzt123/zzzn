"""neural/fabric/semantic_graph — enterprise semantic graph builder"""

from __future__ import annotations

import uuid
from datetime import datetime

from neural.fabric.schemas import EnterpriseSemanticGraph


class EnterpriseSemanticGraphBuilder:
    """Builds enterprise semantic graph with nodes and edges."""

    def build(self, data: dict | None = None) -> dict:
        payload = data or {}
        nodes = payload.get("nodes", [])
        edges = payload.get("edges", [])

        total_nodes = len(nodes)
        total_edges = len(edges)

        # Semantic density: edges / max possible edges
        max_possible = total_nodes * (total_nodes - 1) if total_nodes > 1 else 1
        density = round(total_edges / max_possible, 4) if total_edges > 0 else 0.0

        if total_nodes == 0:
            health = "fragmented"
        elif density < 0.1:
            health = "degraded"
        else:
            health = "healthy"

        return {
            "graph_name": payload.get("graph_name", "enterprise-semantic-graph"),
            "nodes": nodes,
            "edges": edges,
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "semantic_density": density,
            "graph_health": health,
        }

    def to_schema(self, result: dict) -> EnterpriseSemanticGraph:
        return EnterpriseSemanticGraph(
            id=result.get("id", uuid.uuid4().hex),
            graph_name=result.get("graph_name", "enterprise-semantic-graph"),
            nodes=result.get("nodes", []),
            edges=result.get("edges", []),
            total_nodes=result.get("total_nodes", 0),
            total_edges=result.get("total_edges", 0),
            semantic_density=result.get("semantic_density", 0.0),
            graph_health=result.get("graph_health", "healthy"),
            created_at=result.get("created_at", datetime.utcnow()),
        )
