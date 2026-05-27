"""ai_network/workload_routing — workload-driven inference routing"""

from __future__ import annotations

import uuid

from ai_network.schemas import WorkloadAwareInferenceRoute


class WorkloadAwareRouter:
    """Routes inference requests based on workload signature."""

    def __init__(self) -> None:
        self._routes: dict[str, WorkloadAwareInferenceRoute] = {}

    def route(
        self,
        workload_signature: str,
        model: str,
        vendor: str,
        expected_latency_ms: float = 0.0,
        expected_cost: float = 0.0,
        fallback_model: str = "",
        fallback_vendor: str = "",
    ) -> WorkloadAwareInferenceRoute:
        wr = WorkloadAwareInferenceRoute(
            route_id=f"wlr-{uuid.uuid4().hex[:8]}",
            workload_signature=workload_signature,
            routed_model=model,
            routed_vendor=vendor,
            expected_latency_ms=expected_latency_ms,
            expected_cost=expected_cost,
            fallback_model=fallback_model,
            fallback_vendor=fallback_vendor,
        )
        self._routes[wr.route_id] = wr
        return wr

    def resolve(self, workload_signature: str) -> WorkloadAwareInferenceRoute | None:
        for route in self._routes.values():
            if route.workload_signature == workload_signature:
                return route
        return None

    def list_workloads(self) -> list[str]:
        return list({r.workload_signature for r in self._routes.values()})
