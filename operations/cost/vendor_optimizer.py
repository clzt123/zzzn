"""operations/cost/vendor_optimizer — cheapest-viable-vendor routing"""

from __future__ import annotations

import uuid

from operations.cost.schemas import VendorCostBreakdown


class VendorCostOptimizer:
    """Recommends cheapest viable vendor based on cost analysis."""

    def analyze(
        self,
        vendor_costs: dict[str, float],
        vendor_tokens: dict[str, int] | None = None,
    ) -> list[VendorCostBreakdown]:
        vendor_tokens = vendor_tokens or {}
        total_cost = sum(vendor_costs.values()) or 1.0
        results: list[VendorCostBreakdown] = []

        for vendor, cost in vendor_costs.items():
            tokens = vendor_tokens.get(vendor, 0)
            cost_per_1k = (cost / tokens * 1000) if tokens > 0 else 0.0
            results.append(
                VendorCostBreakdown(
                    breakdown_id=f"breakdown-{uuid.uuid4().hex[:8]}",
                    vendor=vendor,
                    total_cost=cost,
                    token_count=tokens,
                    cost_per_1k_tokens=round(cost_per_1k, 6),
                    percentage_of_total=round(cost / total_cost * 100, 2),
                )
            )

        return sorted(results, key=lambda b: b.total_cost)

    def cheapest_vendor(self, breakdowns: list[VendorCostBreakdown]) -> VendorCostBreakdown | None:
        if not breakdowns:
            return None
        return min(breakdowns, key=lambda b: b.total_cost)

    def recommend_switch(
        self,
        current_vendor: str,
        breakdowns: list[VendorCostBreakdown],
    ) -> VendorCostBreakdown | None:
        cheapest = self.cheapest_vendor(breakdowns)
        if cheapest and cheapest.vendor != current_vendor:
            return cheapest
        return None
