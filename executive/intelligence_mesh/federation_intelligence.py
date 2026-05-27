"""executive/intelligence_mesh/federation_intelligence — federation intelligence analysis"""

from __future__ import annotations

import uuid

from executive.intelligence_mesh.schemas import FederationIntelligenceMap


class FederationIntelligenceAnalyzer:
    """Analyzes federation intelligence across all member regions."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        regions = data.get("federated_regions", 0)
        latency = data.get("cross_federation_latency_ms", 0.0)
        compliance = data.get("data_sovereignty_compliance_pct", 100.0)

        health = compliance * 0.5 + max(0, 100 - latency) * 0.3 + min(100, regions * 10) * 0.2

        return {
            "federated_regions": regions,
            "cross_federation_latency_ms": latency,
            "data_sovereignty_compliance_pct": compliance,
            "federation_health_score": round(min(100.0, health), 2),
        }

    def to_schema(self, result: dict) -> FederationIntelligenceMap:
        return FederationIntelligenceMap(
            map_id=f"EIM-FED-{uuid.uuid4().hex[:8]}",
            federated_regions=result["federated_regions"],
            cross_federation_latency_ms=result["cross_federation_latency_ms"],
            data_sovereignty_compliance_pct=result["data_sovereignty_compliance_pct"],
            federation_health_score=result["federation_health_score"],
        )
