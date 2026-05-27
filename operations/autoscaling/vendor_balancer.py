"""operations/autoscaling/vendor_balancer — distribute load across vendors"""

from __future__ import annotations

import uuid

from operations.autoscaling.schemas import VendorLoadBalancer


class VendorBalancer:
    """Manages vendor load distribution and rebalancing."""

    def configure(
        self,
        vendors: list[str] | None = None,
        target_distribution: dict[str, float] | None = None,
        rebalance_threshold: float = 0.1,
    ) -> VendorLoadBalancer:
        vendors = vendors or ["anthropic", "openai"]
        return VendorLoadBalancer(
            balancer_id=f"balancer-{uuid.uuid4().hex[:8]}",
            vendors=vendors,
            target_distribution=target_distribution or {v: 1.0 / len(vendors) for v in vendors},
            rebalance_threshold=rebalance_threshold,
        )

    def update_current(self, balancer: VendorLoadBalancer, distribution: dict[str, float]) -> VendorLoadBalancer:
        balancer.current_distribution = distribution
        return balancer

    def needs_rebalance(self, balancer: VendorLoadBalancer) -> bool:
        if not balancer.current_distribution or not balancer.target_distribution:
            return True
        for vendor, target in balancer.target_distribution.items():
            current = balancer.current_distribution.get(vendor, 0.0)
            if abs(current - target) > balancer.rebalance_threshold:
                return True
        return False

    def rebalance_plan(self, balancer: VendorLoadBalancer) -> dict[str, float]:
        if not self.needs_rebalance(balancer):
            return balancer.current_distribution or balancer.target_distribution

        result: dict[str, float] = {}
        for vendor in balancer.vendors:
            current = (balancer.current_distribution or {}).get(vendor, 0.0)
            target = (balancer.target_distribution or {}).get(vendor, 0.0)
            result[vendor] = current + (target - current) * 0.5
        return result
