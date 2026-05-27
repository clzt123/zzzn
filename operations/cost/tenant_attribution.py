"""operations/cost/tenant_attribution — per-factory cost breakdown"""

from __future__ import annotations

import uuid

from operations.cost.schemas import TenantCostAttribution


class TenantCostAttributor:
    """Attributes platform costs to individual tenants."""

    def attribute(
        self,
        tenant_id: str,
        total_cost: float = 0.0,
        token_usage: int = 0,
        rca_count: int = 0,
    ) -> TenantCostAttribution:
        return TenantCostAttribution(
            attribution_id=f"attr-{uuid.uuid4().hex[:8]}",
            tenant_id=tenant_id,
            total_cost=round(total_cost, 4),
            token_usage=token_usage,
            rca_count=rca_count,
            percentage_of_platform_total=0.0,
        )

    def compute_percentages(self, attributions: list[TenantCostAttribution]) -> list[TenantCostAttribution]:
        total = sum(a.total_cost for a in attributions) or 1.0
        for a in attributions:
            a.percentage_of_platform_total = round(a.total_cost / total * 100, 2)
        return attributions

    def top_tenants(self, attributions: list[TenantCostAttribution], n: int = 5) -> list[TenantCostAttribution]:
        return sorted(attributions, key=lambda a: a.total_cost, reverse=True)[:n]
