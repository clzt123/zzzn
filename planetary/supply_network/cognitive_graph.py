from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, SupplyChainCognitiveGraph


class SupplyChainCognitiveGraphBuilder:
    """Builds cognitive graph representations of planetary supply chains."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        nodes_count = int(src.get("nodes_count", 0))
        edges_count = int(src.get("edges_count", 0))
        critical_paths = list(src.get("critical_paths", []))
        bottleneck_nodes = list(src.get("bottleneck_nodes", []))
        redundancy_score = float(src.get("redundancy_score", 0.0))
        resilience_index = float(src.get("resilience_index", 0.0))
        graph_density = float(src.get("graph_density", 0.0))

        # Clamp scores to [0,1] and counts to non-negative
        if nodes_count < 0:
            nodes_count = 0
        if edges_count < 0:
            edges_count = 0
        if redundancy_score < 0.0:
            redundancy_score = 0.0
        if redundancy_score > 1.0:
            redundancy_score = 1.0
        if resilience_index < 0.0:
            resilience_index = 0.0
        if resilience_index > 1.0:
            resilience_index = 1.0
        if graph_density < 0.0:
            graph_density = 0.0
        if graph_density > 1.0:
            graph_density = 1.0

        # Deterministic SHA-256 hash from data content only
        content = (
            f"{nodes_count}|"
            f"{edges_count}|"
            f"{','.join(critical_paths)}|"
            f"{','.join(sorted(bottleneck_nodes))}|"
            f"{redundancy_score}|"
            f"{resilience_index}|"
            f"{graph_density}"
        )
        graph_hash = hashlib.sha256(content.encode()).hexdigest()

        graph_id = (
            f"{PREFIX}-CG-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        return {
            "graph_id": graph_id,
            "nodes_count": nodes_count,
            "edges_count": edges_count,
            "critical_paths": critical_paths,
            "bottleneck_nodes": bottleneck_nodes,
            "redundancy_score": redundancy_score,
            "resilience_index": resilience_index,
            "graph_density": graph_density,
            "graph_hash": graph_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> SupplyChainCognitiveGraph:
        return SupplyChainCognitiveGraph(**result)
