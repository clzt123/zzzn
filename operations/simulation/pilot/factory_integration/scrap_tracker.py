from __future__ import annotations

import hashlib
from typing import Any

from operations.simulation.pilot.factory_integration.schemas import ScrapReductionTracking


class ScrapReductionTracker:
    """Tracks scrap reduction with tenant isolation."""

    def _validate_tenant(self, tenant_id: str) -> str:
        if not tenant_id or not isinstance(tenant_id, str):
            return "default"
        return tenant_id

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        if data is None:
            data = {}
        before = float(data.get("scrap_rate_before", data.get("scrap_before", 0.15)))
        after = float(data.get("scrap_rate_after", data.get("scrap_after", 0.08)))
        before = max(0.0, min(1.0, before))
        after = max(0.0, min(1.0, after))
        categories = list(data.get("scrap_categories", data.get("categories", [])))
        tenant = self._validate_tenant(data.get("tenant_id", "default"))
        if before > 0:
            reduction = round((before - after) / before, 4)
        else:
            reduction = 0.0
        reduction = max(0.0, min(1.0, reduction))
        return {
            "scrap_rate_before": before,
            "scrap_rate_after": after,
            "reduction_pct": reduction,
            "scrap_categories": categories,
            "tenant_id": tenant,
        }

    def to_schema(self, result: dict[str, Any] | None = None) -> ScrapReductionTracking:
        if result is None:
            result = {}
        categories = list(result.get("scrap_categories", []))
        tenant = self._validate_tenant(result.get("tenant_id", "default"))
        return ScrapReductionTracking(
            scrap_rate_before=round(float(result.get("scrap_rate_before", 0.0)), 4),
            scrap_rate_after=round(float(result.get("scrap_rate_after", 0.0)), 4),
            reduction_pct=round(float(result.get("reduction_pct", 0.0)), 4),
            scrap_categories=categories,
            tenant_id=tenant,
        )
