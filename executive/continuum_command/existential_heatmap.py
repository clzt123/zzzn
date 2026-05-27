"""Existential Governance Heatmap Builder -- maps risk zones across the continuum."""

from __future__ import annotations

import hashlib
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import ExistentialGovernanceHeatmap


class ExistentialGovernanceHeatmapBuilder:
    """Builds existential governance heatmap with risk zone classification."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze existential governance data and return computed metrics.

        Args:
            data: Dict with optional keys: heatmap_id, high_risk_zones,
                  medium_risk_zones, low_risk_zones, heatmap_coverage.

        Returns:
            Dict with computed heatmap metrics.
        """
        if data is None:
            data = {}

        heatmap_id = str(data.get("heatmap_id", f"ECCX-EGH-{uuid4().hex[:8]}"))
        high_risk: list[str] = list(data.get("high_risk_zones", []))
        medium_risk: list[str] = list(data.get("medium_risk_zones", []))
        low_risk: list[str] = list(data.get("low_risk_zones", []))
        heatmap_coverage = float(data.get("heatmap_coverage", 0.0))

        total_zones = len(high_risk) + len(medium_risk) + len(low_risk)
        if total_zones > 0 and heatmap_coverage == 0.0:
            # Weighted coverage: high risk zones reduce coverage more
            weighted = len(low_risk) * 3.0 + len(medium_risk) * 2.0 + len(high_risk) * 1.0
            max_weighted = total_zones * 3.0
            heatmap_coverage = min(100.0, (weighted / max_weighted) * 100.0)
        elif total_zones == 0:
            heatmap_coverage = max(heatmap_coverage, 0.0)

        heatmap_coverage = min(100.0, max(0.0, heatmap_coverage))

        # Compute integrity hash
        payload = (
            f"{heatmap_id}:{len(high_risk)}:{len(medium_risk)}:"
            f"{len(low_risk)}:{heatmap_coverage:.2f}"
        )
        heatmap_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "heatmap_id": heatmap_id,
            "high_risk_zones": high_risk,
            "medium_risk_zones": medium_risk,
            "low_risk_zones": low_risk,
            "heatmap_coverage": round(heatmap_coverage, 2),
            "heatmap_hash": heatmap_hash,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> ExistentialGovernanceHeatmap:
        """Convert analysis result dict to an ExistentialGovernanceHeatmap schema.

        Args:
            data: Raw analysis data.

        Returns:
            ExistentialGovernanceHeatmap instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "heatmap_id": result["heatmap_id"],
            "high_risk_zones": result["high_risk_zones"],
            "medium_risk_zones": result["medium_risk_zones"],
            "low_risk_zones": result["low_risk_zones"],
            "heatmap_coverage": result["heatmap_coverage"],
        }
        return ExistentialGovernanceHeatmap(**schema_fields)
