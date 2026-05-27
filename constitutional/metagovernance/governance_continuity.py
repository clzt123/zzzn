from __future__ import annotations

from typing import Any

from constitutional.metagovernance.schemas import GovernanceContinuityGraph


DEFAULT_CONTINUITY_NODES: list[str] = [
    "root_governance",
    "executive_branch",
    "legislative_branch",
    "judicial_branch",
    "oversight_body",
]

DEFAULT_CONTINUITY_EDGES: list[str] = [
    "root_governance->executive_branch",
    "root_governance->legislative_branch",
    "root_governance->judicial_branch",
    "executive_branch->oversight_body",
    "legislative_branch->oversight_body",
    "judicial_branch->oversight_body",
]


class GovernanceContinuityGraphBuilder:
    """Engine for building and analyzing governance continuity graphs.

    Constructs a directed graph of governance entities and their relationships,
    computing structural properties such as density and path counts that reflect
    the resilience of the governance structure.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data if data is not None else {}

    def assess(self) -> dict[str, Any]:
        nodes: list[str] = self.data.get(
            "nodes", list(DEFAULT_CONTINUITY_NODES)
        )
        edges: list[str] = self.data.get(
            "edges", list(DEFAULT_CONTINUITY_EDGES)
        )

        if not nodes:
            nodes = ["standalone_node"]
        if not edges:
            edges = []

        n = len(nodes)
        e = len(edges)
        max_edges = n * (n - 1) if n > 1 else 1
        graph_density = e / max_edges

        continuity_path_count = max(1, e - (n - 1) + 1)

        return {
            "continuity_nodes": nodes,
            "continuity_edges": edges,
            "graph_density": round(graph_density, 4),
            "continuity_path_count": continuity_path_count,
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> GovernanceContinuityGraph:
        return GovernanceContinuityGraph(**result)
