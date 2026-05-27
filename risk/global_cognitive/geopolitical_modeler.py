"""risk/global_cognitive/geopolitical_modeler — geopolitical dependency modeling and risk implications"""

from __future__ import annotations

import uuid

from risk.global_cognitive.schemas import GeopoliticalDependencyModel


class GeopoliticalDependencyModeler:
    """Models geopolitical dependencies and their risk implications."""

    def model(self, data: dict | None = None) -> dict:
        data = data or {}

        source = data.get("source_region", "unknown")
        dep_graph: dict[str, list[str]] = data.get("dependency_graph", {})
        stability_scores = data.get("stability_scores", {})

        critical: list[str] = []
        risk_exposure = 0.0
        total_deps = 0

        for region, deps in dep_graph.items():
            total_deps += len(deps)
            stability = stability_scores.get(region, 80.0)
            if stability < 50:
                critical.append(region)
                risk_exposure += (100.0 - stability) * len(deps)

        risk_exposure = min(100.0, risk_exposure / 5.0)
        diversification = max(0.0, 100.0 - risk_exposure * 0.8)

        return {
            "source_region": source,
            "dependency_graph": dep_graph,
            "risk_exposure_score": round(risk_exposure, 2),
            "critical_dependencies": critical,
            "diversification_index": round(diversification, 2),
        }

    def to_schema(self, result: dict) -> GeopoliticalDependencyModel:
        return GeopoliticalDependencyModel(
            model_id=f"RGC-GDM-{uuid.uuid4().hex[:8]}",
            source_region=result["source_region"],
            dependency_graph=result["dependency_graph"],
            risk_exposure_score=result["risk_exposure_score"],
            critical_dependencies=result["critical_dependencies"],
            diversification_index=result["diversification_index"],
        )
