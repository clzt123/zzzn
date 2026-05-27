from __future__ import annotations

import uuid
from typing import Any

from cognition.continuum_fabric.schemas import CognitionContinuityTopology


__version__: str = "1.0.0"

PREFIX = "CCF"


class CognitionContinuityTopologyBuilder:
    """Builds a cognition continuity topology graph from provided data."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Construct a cognitive topology with nodes and edges."""
        payload = data if data is not None else self._data

        cognitive_nodes = list(payload.get("cognitive_nodes") or payload.get("nodes") or [])
        if not cognitive_nodes:
            cognitive_nodes = ["default-node-0", "default-node-1", "default-node-2"]

        continuity_edges = list(payload.get("continuity_edges") or payload.get("edges") or [])
        if not continuity_edges:
            continuity_edges = [f"{cognitive_nodes[i]}-{cognitive_nodes[(i + 1) % len(cognitive_nodes)]}"
                               for i in range(len(cognitive_nodes))]

        continuity_path_count = len(continuity_edges)
        topology_stability = 1.0 / (1.0 + float(len(cognitive_nodes)) * 0.01)

        return {
            "topology_id": f"{PREFIX}-CCT-{uuid.uuid4().hex[:8]}",
            "cognitive_nodes": cognitive_nodes,
            "continuity_edges": continuity_edges,
            "topology_stability": round(topology_stability, 6),
            "continuity_path_count": continuity_path_count,
        }

    def to_schema(self, result: dict[str, Any]) -> CognitionContinuityTopology:
        """Convert a process result dict into a validated schema instance."""
        return CognitionContinuityTopology(**result)
