"""neural/fabric/reasoning_graph — cross-domain reasoning graph builder"""

from __future__ import annotations

import uuid
from datetime import datetime

from neural.fabric.schemas import CrossDomainReasoningGraph


class CrossDomainReasoningGraphBuilder:
    """Builds cross-domain reasoning graph connecting MES, RCA, ops, and governance nodes."""

    def build(self, data: dict | None = None) -> dict:
        payload = data or {}
        mes_nodes = payload.get("mes_nodes", [])
        rca_nodes = payload.get("rca_nodes", [])
        ops_nodes = payload.get("ops_nodes", [])
        governance_nodes = payload.get("governance_nodes", [])
        cross_domain_edges = payload.get("cross_domain_edges", [])

        domain_count = 0
        if mes_nodes:
            domain_count += 1
        if rca_nodes:
            domain_count += 1
        if ops_nodes:
            domain_count += 1
        if governance_nodes:
            domain_count += 1

        total_nodes = len(mes_nodes) + len(rca_nodes) + len(ops_nodes) + len(governance_nodes)
        coverage = (domain_count / 4.0) * 100.0 if total_nodes > 0 else 0.0

        if domain_count == 4 and len(cross_domain_edges) > 0:
            reasoning_status = "complete"
        elif domain_count >= 2:
            reasoning_status = "incomplete"
        else:
            reasoning_status = "stale"

        reasoning_depth = max(
            len(mes_nodes), len(rca_nodes), len(ops_nodes), len(governance_nodes)
        )

        return {
            "mes_nodes": mes_nodes,
            "rca_nodes": rca_nodes,
            "ops_nodes": ops_nodes,
            "governance_nodes": governance_nodes,
            "cross_domain_edges": cross_domain_edges,
            "reasoning_depth": reasoning_depth,
            "domain_count": domain_count,
            "coverage_pct": round(coverage, 2),
            "reasoning_status": reasoning_status,
            "updated_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict) -> CrossDomainReasoningGraph:
        return CrossDomainReasoningGraph(
            id=result.get("id", uuid.uuid4().hex),
            graph_name=result.get("graph_name", "cross-domain-reasoning-graph"),
            mes_nodes=result.get("mes_nodes", []),
            rca_nodes=result.get("rca_nodes", []),
            ops_nodes=result.get("ops_nodes", []),
            governance_nodes=result.get("governance_nodes", []),
            cross_domain_edges=result.get("cross_domain_edges", []),
            reasoning_depth=result.get("reasoning_depth", 0),
            domain_count=result.get("domain_count", 4),
            coverage_pct=result.get("coverage_pct", 0.0),
            reasoning_status=result.get("reasoning_status", "complete"),
            updated_at=result.get("updated_at", datetime.utcnow()),
        )
