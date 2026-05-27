"""ai_network/router — multi-vendor model router"""

from __future__ import annotations

import uuid

from ai_network.schemas import ModelRoute


class MultiModelRouter:
    """Routes requests across multiple AI models and vendors."""

    def __init__(self) -> None:
        self._routes: dict[str, ModelRoute] = {}

    def register_route(
        self,
        model_name: str,
        vendor: str,
        capability: str = "chat",
        priority: int = 0,
        cost_per_1k: float = 0.0,
        avg_latency_ms: float = 0.0,
        region: str = "",
    ) -> ModelRoute:
        route = ModelRoute(
            route_id=f"route-{uuid.uuid4().hex[:8]}",
            model_name=model_name,
            vendor=vendor,
            capability=capability,
            priority=priority,
            cost_per_1k_tokens=cost_per_1k,
            avg_latency_ms=avg_latency_ms,
            region=region,
        )
        self._routes[route.route_id] = route
        return route

    def resolve(
        self,
        capability: str | None = None,
        vendor: str | None = None,
        region: str | None = None,
        max_latency_ms: float | None = None,
    ) -> ModelRoute | None:
        candidates = [r for r in self._routes.values() if r.active]
        if capability:
            candidates = [r for r in candidates if r.capability == capability]
        if vendor:
            candidates = [r for r in candidates if r.vendor == vendor]
        if region:
            candidates = [r for r in candidates if r.region == region]
        if max_latency_ms is not None:
            candidates = [r for r in candidates if r.avg_latency_ms <= max_latency_ms]
        if not candidates:
            return None
        candidates.sort(key=lambda r: (-r.priority, r.avg_latency_ms))
        return candidates[0]

    def list_routes(self, active_only: bool = False) -> list[ModelRoute]:
        routes = list(self._routes.values())
        if active_only:
            routes = [r for r in routes if r.active]
        return routes

    def deactivate(self, route_id: str) -> None:
        if route_id in self._routes:
            self._routes[route_id].active = False

    def cheapest(self, capability: str | None = None) -> ModelRoute | None:
        candidates = [r for r in self._routes.values() if r.active]
        if capability:
            candidates = [r for r in candidates if r.capability == capability]
        if not candidates:
            return None
        return min(candidates, key=lambda r: r.cost_per_1k_tokens)
