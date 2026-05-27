"""ConstitutionalInheritanceGraphBuilder — builds inheritance topology."""
from __future__ import annotations

import hashlib
from typing import Any

from constitutional.evolution.schemas import ConstitutionalInheritanceGraph


class ConstitutionalInheritanceGraphBuilder:
    """Builds and analyzes constitutional inheritance graphs across generations.

    Tracks parent-child relationships and computes inheritance depth and integrity.
    """

    def build(self, data: dict[str, Any]) -> dict[str, Any]:
        """Construct an inheritance graph node.

        Parameters
        ----------
        data : dict
            Expected keys:
            - parent (str) — parent constitution identifier/hash
            - children (list[str]) — child constitution identifiers
            - depth (int, optional) — current inheritance depth
            - prior_integrity (float, optional) — integrity from prior generation

        Returns
        -------
        dict[str, Any]
        """
        parent: str = str(data.get("parent", ""))
        children: list[str] = list(data.get("children", []))
        depth: int = int(data.get("depth", 0))
        prior_integrity: float = float(data.get("prior_integrity", 1.0))

        # Inheritance depth: incremented from parent
        inheritance_depth: int = depth + 1 if parent else depth

        # Inheritance integrity: degrades slightly with depth
        integrity_decay: float = 0.01 * inheritance_depth
        inheritance_integrity: float = round(
            max(0.0, min(1.0, prior_integrity - integrity_decay)),
            4,
        )

        # Build a unique hash for this inheritance node
        content = parent + "".join(sorted(children)) + str(inheritance_depth)
        node_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

        result = {
            "inheritance_id": data.get("inheritance_id", ""),
            "parent_constitution": parent,
            "child_constitutions": children,
            "inheritance_depth": inheritance_depth,
            "inheritance_integrity": inheritance_integrity,
            "_node_hash": node_hash,
        }
        return result

    def analyze_lineage(
        self, generations: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Analyze a multi-generation inheritance chain.

        Parameters
        ----------
        generations : list[dict]
            Each dict with keys 'parent', 'children', and optionally 'depth'.

        Returns
        -------
        dict with aggregated lineage analysis.
        """
        nodes: list[dict[str, Any]] = []
        total_integrity: float = 0.0

        for i, gen in enumerate(generations):
            gen_with_depth = dict(gen)
            gen_with_depth.setdefault("depth", i)
            gen_with_depth.setdefault("prior_integrity", total_integrity if i > 0 else 1.0)
            node = self.build(gen_with_depth)
            nodes.append(node)
            total_integrity = node["inheritance_integrity"]

        # Aggregate hash of all node hashes
        chain_content = "".join(str(n.get("_node_hash", "")) for n in nodes)
        chain_hash = hashlib.sha256(chain_content.encode("utf-8")).hexdigest()

        return {
            "nodes": nodes,
            "chain_depth": len(generations),
            "chain_integrity": round(total_integrity, 4),
            "chain_hash": chain_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalInheritanceGraph:
        """Convert a result dict into a ConstitutionalInheritanceGraph model."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return ConstitutionalInheritanceGraph(**schema_data)
