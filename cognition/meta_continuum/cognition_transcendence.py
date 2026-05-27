from __future__ import annotations

import uuid
from typing import Any

from cognition.meta_continuum.schemas import CognitionTranscendenceTopology


__version__: str = "1.0.0"

PREFIX = "CMC"


class CognitionTranscendenceTopologyBuilder:
    """Builds transcendence topology graphs with nodes, edges, and complexity metrics."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyse transcendence topology from supplied node/edge data."""
        payload = data if data is not None else self._data

        transcendence_nodes = list(payload.get("transcendence_nodes") or payload.get("nodes") or [])
        if not transcendence_nodes:
            transcendence_nodes = ["default-node-0"]

        transcendence_edges = list(payload.get("transcendence_edges") or payload.get("edges") or [])
        if not transcendence_edges:
            transcendence_edges = ["default-edge-0"]

        node_count = max(1, len(transcendence_nodes))
        edge_count = len(transcendence_edges)
        transcendence_path_count = int(payload.get("transcendence_path_count", 0) or 0)
        if transcendence_path_count == 0:
            transcendence_path_count = edge_count

        topology_complexity = min(1.0, (float(edge_count) / float(node_count)) * 0.5)

        return {
            "topology_id": f"{PREFIX}-CTT-{uuid.uuid4().hex[:8]}",
            "transcendence_nodes": transcendence_nodes,
            "transcendence_edges": transcendence_edges,
            "topology_complexity": round(topology_complexity, 6),
            "transcendence_path_count": transcendence_path_count,
        }

    def to_schema(self, result: dict[str, Any]) -> CognitionTranscendenceTopology:
        """Convert a process result dict into a validated schema instance."""
        return CognitionTranscendenceTopology(**result)
