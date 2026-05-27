"""risk/global_cognitive/systemic_risk — enterprise-wide systemic risk analysis with correlation chains"""

from __future__ import annotations

import uuid
from collections import deque

from risk.global_cognitive.schemas import EnterpriseSystemicRisk


class EnterpriseSystemicRiskAnalyzer:
    """Analyzes enterprise-wide systemic risk with correlation chain discovery."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        components = data.get("components", [])
        dependencies = data.get("dependencies", {})
        risk_levels = data.get("risk_levels", {})

        # Discover correlation chains via BFS from each critical node
        chains: list[list[str]] = []
        critical_nodes: list[str] = []
        total_interconn = 0

        for comp in components:
            level = risk_levels.get(comp, 0.0)
            if level > 50:
                critical_nodes.append(comp)

            # BFS from this component
            visited: set[str] = {comp}
            queue: deque[tuple[str, list[str]]] = deque()
            queue.append((comp, [comp]))

            while queue:
                node, path = queue.popleft()
                if len(path) >= 2:
                    chains.append(path)
                    total_interconn += 1

                for neighbor in dependencies.get(node, []):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append((neighbor, path + [neighbor]))

        interconnectedness = min(100.0, total_interconn * 10.0)
        contagion = len(dependencies)

        # Systemic failure probability
        avg_critical_risk = (
            sum(risk_levels.get(n, 0.0) for n in critical_nodes) / max(len(critical_nodes), 1)
        )
        systemic_prob = min(100.0, avg_critical_risk * 0.6 + interconnectedness * 0.4)

        return {
            "systemic_failure_probability": round(systemic_prob, 2),
            "correlation_chains": chains,
            "critical_nodes": critical_nodes,
            "interconnectedness_score": round(interconnectedness, 2),
            "contagion_vector_count": contagion,
        }

    def to_schema(self, result: dict) -> EnterpriseSystemicRisk:
        return EnterpriseSystemicRisk(
            risk_id=f"RGC-ESR-{uuid.uuid4().hex[:8]}",
            systemic_failure_probability=result["systemic_failure_probability"],
            correlation_chains=result["correlation_chains"],
            critical_nodes=result["critical_nodes"],
            interconnectedness_score=result["interconnectedness_score"],
            contagion_vector_count=result["contagion_vector_count"],
        )
