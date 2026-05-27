"""risk/predictive/cascading_predictor — cascading enterprise risk prediction"""

from __future__ import annotations

import uuid
from collections import deque

from risk.predictive.schemas import CascadingEnterpriseRisk


class CascadingEnterpriseRiskPredictor:
    """Predicts cascading risk propagation across enterprise domains."""

    def predict(self, data: dict | None = None) -> dict:
        data = data or {}

        source = data.get("source_domain", "unknown")
        risk_level = data.get("risk_level", 50.0)
        dependencies = data.get("dependencies", {})
        domain_risks = data.get("domain_risks", {})

        # BFS cascade simulation
        visited: set[str] = {source}
        queue: deque[tuple[str, list[str]]] = deque()
        queue.append((source, [source]))
        cascade_paths: list[list[str]] = []
        blast_radius = 0

        while queue:
            node, path = queue.popleft()
            cascade_paths.append(path)
            blast_radius += 1

            for neighbor in dependencies.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        cascade_prob = min(100.0, risk_level * (1 + 0.2 * len(visited)))
        mitigations = [
            f"Isolate {source} from dependent domains",
            f"Pre-scale resources in {len(visited) - 1} downstream domains",
            "Activate cross-region failover",
        ]

        return {
            "source_domain": source,
            "cascade_path": cascade_paths,
            "probability_of_cascade": round(cascade_prob, 2),
            "estimated_blast_radius": blast_radius,
            "mitigation_options": mitigations,
        }

    def to_schema(self, result: dict) -> CascadingEnterpriseRisk:
        return CascadingEnterpriseRisk(
            risk_id=f"RP-CAS-{uuid.uuid4().hex[:8]}",
            source_domain=result["source_domain"],
            cascade_path=result["cascade_path"],
            probability_of_cascade=result["probability_of_cascade"],
            estimated_blast_radius=result["estimated_blast_radius"],
            mitigation_options=result["mitigation_options"],
        )
