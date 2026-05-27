from __future__ import annotations

import hashlib
from typing import Any, Optional

from .schemas import FactoryNeighborTopology


class FactoryNeighborTopologyManager:
    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        factory_nodes: list[str] = list(src.get("factory_nodes", []))
        neighbor_links: list[str] = list(src.get("neighbor_links", []))
        raw_stability = float(src.get("topology_stability", 0.0))
        topology_stability = round(max(0.0, min(1.0, raw_stability)), 4)
        communication_latency = round(max(0.0, float(src.get("communication_latency", 0.0))), 4)

        hash_input = "|".join([
            ",".join(sorted(factory_nodes)),
            ",".join(sorted(neighbor_links)),
            str(round(topology_stability, 4)),
            str(round(communication_latency, 4)),
        ])
        topology_hash = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "factory_nodes": factory_nodes,
            "neighbor_links": neighbor_links,
            "topology_stability": round(topology_stability, 4),
            "communication_latency": round(communication_latency, 4),
            "topology_hash": topology_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> FactoryNeighborTopology:
        return FactoryNeighborTopology(
            factory_nodes=result.get("factory_nodes", []),
            neighbor_links=result.get("neighbor_links", []),
            topology_stability=result.get("topology_stability", 0.0),
            communication_latency=result.get("communication_latency", 0.0),
            topology_hash=result.get("topology_hash", ""),
        )
