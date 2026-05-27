"""risk/global_cognitive/mitigation_grapher — builds mitigation strategy graph from risk assessments"""

from __future__ import annotations

import uuid

from risk.global_cognitive.schemas import MitigationStrategyGraph


class MitigationStrategyGrapher:
    """Builds mitigation strategy graph from risk assessments."""

    def graph(self, data: dict | None = None) -> dict:
        data = data or {}

        risks = data.get("risks", [])
        mitigation_options = data.get("mitigation_options", {})
        cost_estimates = data.get("cost_estimates", {})

        nodes: list[str] = []
        edges: list[tuple[str, str]] = []
        paths: list[list[str]] = []

        for risk in risks:
            risk_id = risk.get("id", f"risk-{len(nodes)}")
            nodes.append(risk_id)

            mitigations = mitigation_options.get(risk_id, [])
            for i, mit in enumerate(mitigations):
                mit_id = f"{risk_id}-mit-{i}"
                if mit_id not in nodes:
                    nodes.append(mit_id)
                edges.append((risk_id, mit_id))
                paths.append([risk_id, mit_id])

        # Add cross-mitigation edges for related risks
        for i in range(len(risks) - 1):
            r1 = risks[i].get("id", f"risk-{i}")
            r2 = risks[i + 1].get("id", f"risk-{i+1}")
            edges.append((r1, r2))

        total_cost = sum(cost_estimates.values())
        covered = sum(1 for n in nodes if n in cost_estimates)
        coverage = (covered / max(len(nodes), 1)) * 100.0

        return {
            "nodes": nodes,
            "edges": edges,
            "strategy_paths": paths,
            "cost_estimates": cost_estimates,
            "coverage_pct": round(coverage, 2),
        }

    def to_schema(self, result: dict) -> MitigationStrategyGraph:
        return MitigationStrategyGraph(
            graph_id=f"RGC-MSG-{uuid.uuid4().hex[:8]}",
            nodes=result["nodes"],
            edges=result["edges"],
            strategy_paths=result["strategy_paths"],
            cost_estimates=result["cost_estimates"],
            coverage_pct=result["coverage_pct"],
        )
