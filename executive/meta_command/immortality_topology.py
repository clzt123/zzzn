"""Constitutional Immortality Topology Mapper — maps immortality nodes and convergence."""

from __future__ import annotations

from typing import Any

from executive.meta_command.schemas import ConstitutionalImmortalityTopology


class ConstitutionalImmortalityTopologyMapper:
    """Maps constitutional immortality topology across meta-civilization structures."""

    def map(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Map immortality topology data and return computed metrics.

        Args:
            data: Dict with optional keys: topology_id, immortality_nodes,
                  immortality_branches, topology_health, convergence_index.

        Returns:
            Dict with computed topology metrics.
        """
        if data is None:
            data = {}

        topology_id = data.get("topology_id", None)
        immortality_nodes: list[str] = list(data.get("immortality_nodes", []))
        immortality_branches = int(data.get("immortality_branches", 0))
        topology_health = float(data.get("topology_health", 0.0))
        convergence_index = float(data.get("convergence_index", 0.0))

        # Auto-compute branches from node count
        if "immortality_nodes" in data:
            node_count = len(immortality_nodes)
            immortality_branches = max(0, (node_count // 2) + (node_count % 2))

        # Auto-compute topology health from node count
        if "immortality_nodes" in data:
            node_count = len(immortality_nodes)
            if node_count > 0:
                topology_health = min(100.0, node_count * 10.0)
            else:
                topology_health = 0.0

        # Auto-compute convergence from branch count
        if "immortality_branches" in data:
            if immortality_branches > 0:
                convergence_index = min(1.0, immortality_branches / 10.0)

        return {
            "topology_id": topology_id or "EMC-TOP-0001",
            "immortality_nodes": immortality_nodes,
            "immortality_branches": immortality_branches,
            "topology_health": round(topology_health, 2),
            "convergence_index": round(convergence_index, 4),
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> ConstitutionalImmortalityTopology:
        """Convert map result dict to a ConstitutionalImmortalityTopology schema.

        Args:
            data: Raw map data.

        Returns:
            ConstitutionalImmortalityTopology instance.
        """
        result = self.map(data)
        return ConstitutionalImmortalityTopology(**result)
