from __future__ import annotations

import hashlib
from typing import Any, Optional

from .schemas import SwarmKnowledgeGraph


class SwarmKnowledgeGraphBuilder:
    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        nodes: list[str] = list(src.get("nodes", []))
        edges: list[str] = list(src.get("edges", []))

        # graph_density: for an undirected graph, max edges = n*(n-1)/2
        n = len(nodes)
        if n > 1:
            max_edges = n * (n - 1) / 2.0
            graph_density = round(len(edges) / max_edges, 4)
        else:
            graph_density = 0.0

        # knowledge_coverage: from data or compute from nodes
        knowledge_coverage = float(src.get("knowledge_coverage", 0.0))
        if knowledge_coverage == 0.0 and "total_possible_nodes" in src:
            total_possible = max(1, int(src["total_possible_nodes"]))
            knowledge_coverage = round(n / total_possible, 4)

        hash_input = "|".join([
            ",".join(sorted(nodes)),
            ",".join(sorted(edges)),
            str(round(graph_density, 4)),
            str(round(knowledge_coverage, 4)),
        ])
        graph_hash = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "nodes": nodes,
            "edges": edges,
            "graph_density": round(graph_density, 4),
            "knowledge_coverage": round(knowledge_coverage, 4),
            "graph_hash": graph_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> SwarmKnowledgeGraph:
        return SwarmKnowledgeGraph(
            nodes=result.get("nodes", []),
            edges=result.get("edges", []),
            graph_density=result.get("graph_density", 0.0),
            knowledge_coverage=result.get("knowledge_coverage", 0.0),
            graph_hash=result.get("graph_hash", ""),
        )
