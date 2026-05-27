"""Constitutional Evolution Topology Mapper -- maps constitutional evolution pathways."""

from __future__ import annotations

import hashlib
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import ConstitutionalEvolutionTopology


class ConstitutionalEvolutionTopologyMapper:
    """Maps constitutional evolution topology and convergence patterns."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze evolution topology data and return computed metrics.

        Args:
            data: Dict with optional keys: topology_id, evolution_nodes,
                  evolution_branches, topology_coherence, convergence_patterns.

        Returns:
            Dict with computed topology metrics.
        """
        if data is None:
            data = {}

        topology_id = str(data.get("topology_id", f"ECCX-CET-{uuid4().hex[:8]}"))
        evolution_nodes: list[str] = list(data.get("evolution_nodes", []))
        evolution_branches = int(data.get("evolution_branches", 0))
        topology_coherence = float(data.get("topology_coherence", 0.0))
        convergence_patterns: list[str] = list(
            data.get("convergence_patterns", [])
        )

        # Compute topology coherence
        if len(evolution_nodes) > 0 and topology_coherence == 0.0:
            branch_ratio = evolution_branches / len(evolution_nodes) if evolution_branches > 0 else 0.0
            converge_factor = len(convergence_patterns) / len(evolution_nodes) if convergence_patterns else 0.0
            topology_coherence = min(100.0, (1.0 - branch_ratio + converge_factor) * 50.0)
        elif len(evolution_nodes) == 0:
            topology_coherence = max(topology_coherence, 0.0)

        topology_coherence = min(100.0, max(0.0, topology_coherence))

        # Compute integrity hash
        payload = (
            f"{topology_id}:{len(evolution_nodes)}:{evolution_branches}:"
            f"{topology_coherence:.2f}:{len(convergence_patterns)}"
        )
        topo_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "topology_id": topology_id,
            "evolution_nodes": evolution_nodes,
            "evolution_branches": evolution_branches,
            "topology_coherence": round(topology_coherence, 2),
            "convergence_patterns": convergence_patterns,
            "topology_hash": topo_hash,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> ConstitutionalEvolutionTopology:
        """Convert analysis result dict to a ConstitutionalEvolutionTopology schema.

        Args:
            data: Raw analysis data.

        Returns:
            ConstitutionalEvolutionTopology instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "topology_id": result["topology_id"],
            "evolution_nodes": result["evolution_nodes"],
            "evolution_branches": result["evolution_branches"],
            "topology_coherence": result["topology_coherence"],
            "convergence_patterns": result["convergence_patterns"],
        }
        return ConstitutionalEvolutionTopology(**schema_fields)
