"""cognitive/policy/dependency_grapher — policy dependency graph construction and analysis"""

from __future__ import annotations

import uuid
from collections import deque

from cognitive.policy.schemas import PolicyDependencyGraph


class PolicyDependencyGrapher:
    """Builds and analyzes dependency graphs between enterprise policies."""

    def build_graph(
        self,
        policies: list[dict] | None = None,
        dependencies: dict[str, list[str]] | None = None,
    ) -> dict:
        policies = policies or []
        dependencies = dependencies or {}

        nodes = [p.get("policy_id", f"P{i}") for i, p in enumerate(policies)]
        if not nodes and dependencies:
            nodes = list(dependencies.keys())

        edges: list[dict] = []
        for source, targets in dependencies.items():
            for target in targets:
                edges.append({"source": source, "target": target, "type": "depends_on"})

        # Find roots (nodes with no incoming edges)
        has_incoming: set[str] = set()
        for edge in edges:
            has_incoming.add(edge["target"])
        root_policies = [n for n in nodes if n not in has_incoming]

        # Find leaves (nodes with no outgoing edges)
        has_outgoing: set[str] = set()
        for edge in edges:
            has_outgoing.add(edge["source"])
        leaf_policies = [n for n in nodes if n not in has_outgoing]

        # Detect cycles via topological sort
        cyclic = self._detect_cycles(nodes, edges)

        return {
            "nodes": nodes,
            "edges": edges,
            "root_policies": root_policies,
            "leaf_policies": leaf_policies,
            "cyclic_dependencies": cyclic,
        }

    def _detect_cycles(self, nodes: list[str], edges: list[dict]) -> list[list[str]]:
        # Build adjacency list
        adj: dict[str, list[str]] = {n: [] for n in nodes}
        for edge in edges:
            adj[edge["source"]].append(edge["target"])

        WHITE, GRAY, BLACK = 0, 1, 2
        color: dict[str, int] = {n: WHITE for n in nodes}
        cycles: list[list[str]] = []

        def dfs(node: str, path: list[str]) -> None:
            color[node] = GRAY
            path.append(node)
            for neighbor in adj.get(node, []):
                if color.get(neighbor) == GRAY:
                    idx = path.index(neighbor) if neighbor in path else 0
                    cycles.append(path[idx:])
                elif color.get(neighbor) == WHITE:
                    dfs(neighbor, path)
            path.pop()
            color[node] = BLACK

        for node in nodes:
            if color.get(node) == WHITE:
                dfs(node, [])

        return cycles

    def to_schema(self, result: dict) -> PolicyDependencyGraph:
        return PolicyDependencyGraph(
            graph_id=f"CP-GRAPH-{uuid.uuid4().hex[:8]}",
            nodes=result["nodes"],
            edges=result["edges"],
            root_policies=result["root_policies"],
            leaf_policies=result["leaf_policies"],
            cyclic_dependencies=result["cyclic_dependencies"],
        )
