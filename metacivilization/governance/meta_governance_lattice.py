from __future__ import annotations

from typing import Any

from metacivilization.governance.schemas import MetaGovernanceLattice


class MetaGovernanceLatticeBuilder:
    """Constructs a meta-governance lattice across multiple governance dimensions.

    Builds lattice nodes from governance_dimensions and computes cross-linkage
    density and overall lattice stability from the input data.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def build(self) -> dict[str, Any]:
        dimensions = self._data.get("governance_dimensions", [])
        nodes = self._data.get("lattice_nodes", len(dimensions) * 2) if dimensions else self._data.get("lattice_nodes", 0)
        cross_linkage = self._data.get("cross_linkage_density", len(dimensions) * 0.15 if dimensions else 0.0)
        stability = self._data.get(
            "lattice_stability",
            min(1.0, (nodes * cross_linkage) / (nodes + 1.0) if nodes > 0 else 0.0),
        )
        return {
            "governance_dimensions": dimensions,
            "lattice_nodes": int(nodes),
            "cross_linkage_density": float(cross_linkage),
            "lattice_stability": float(stability),
        }

    def to_schema(self, result: dict[str, Any]) -> MetaGovernanceLattice:
        return MetaGovernanceLattice(
            governance_dimensions=result["governance_dimensions"],
            lattice_nodes=result["lattice_nodes"],
            cross_linkage_density=result["cross_linkage_density"],
            lattice_stability=result["lattice_stability"],
        )
