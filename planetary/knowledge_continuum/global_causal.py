from __future__ import annotations

import hashlib
from typing import Any

from planetary.knowledge_continuum.schemas import GlobalCausalGraph


class GlobalCausalGraphBuilder:
    """Builds global causal graphs linking root causes to effects.

    Computes causal edges, strength metrics, and graph completeness
    with deterministic graph hashes for cryptographic verification.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def run(self) -> dict[str, Any]:
        root_cause_nodes = self._data.get("root_cause_nodes", [])
        effect_nodes = self._data.get("effect_nodes", [])
        causal_edges_count = self._data.get("causal_edges_count", len(root_cause_nodes) * len(effect_nodes))
        causal_strength_mean = self._clamp(self._data.get("causal_strength_mean", 0.0))
        confounding_factors = self._data.get("confounding_factors", [])
        graph_completeness = self._clamp(self._data.get("graph_completeness", 0.0))
        verified_edges_pct = self._clamp(self._data.get("verified_edges_pct", 0.0))
        graph_hash = self._compute_hash(
            root_cause_nodes, effect_nodes, causal_edges_count,
            causal_strength_mean, confounding_factors,
            graph_completeness, verified_edges_pct,
        )
        return {
            "root_cause_nodes": root_cause_nodes,
            "effect_nodes": effect_nodes,
            "causal_edges_count": int(causal_edges_count),
            "causal_strength_mean": round(causal_strength_mean, 4),
            "confounding_factors": confounding_factors,
            "graph_completeness": round(graph_completeness, 4),
            "verified_edges_pct": round(verified_edges_pct, 4),
            "graph_hash": graph_hash,
        }

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    def _compute_hash(
        self,
        roots: list[str],
        effects: list[str],
        edges: int,
        strength: float,
        confounders: list[str],
        completeness: float,
        verified: float,
    ) -> str:
        content = (
            f"{'|'.join(sorted(roots))}|"
            f"{'|'.join(sorted(effects))}|"
            f"{edges}|{strength:.4f}|"
            f"{'|'.join(sorted(confounders))}|"
            f"{completeness:.4f}|{verified:.4f}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> GlobalCausalGraph:
        return GlobalCausalGraph(
            root_cause_nodes=result["root_cause_nodes"],
            effect_nodes=result["effect_nodes"],
            causal_edges_count=result["causal_edges_count"],
            causal_strength_mean=result["causal_strength_mean"],
            confounding_factors=result["confounding_factors"],
            graph_completeness=result["graph_completeness"],
            verified_edges_pct=result["verified_edges_pct"],
            graph_hash=result["graph_hash"],
        )
