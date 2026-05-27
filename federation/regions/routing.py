"""federation/regions/routing — regional routing and latency-aware pathing"""

from __future__ import annotations

import uuid

from federation.regions.schemas import LatencyAwareRoute, RegionalRoutingRule


class RegionalRouter:
    """Manages routing rules and latency-optimized path selection."""

    def __init__(self) -> None:
        self._rules: list[RegionalRoutingRule] = []

    def add_rule(self, rule: RegionalRoutingRule) -> RegionalRoutingRule:
        self._rules.append(rule)
        return rule

    def resolve(self, source: str, target: str) -> RegionalRoutingRule | None:
        candidates = [
            r for r in self._rules
            if r.active and r.source_region == source and r.target_region == target
        ]
        if not candidates:
            return None
        candidates.sort(key=lambda r: r.priority, reverse=True)
        return candidates[0]

    def list_rules(self, active_only: bool = True) -> list[RegionalRoutingRule]:
        if active_only:
            return [r for r in self._rules if r.active]
        return list(self._rules)

    def latency_route(
        self,
        source: str,
        target: str,
        latency_ms: float,
        threshold: float = 100.0,
    ) -> LatencyAwareRoute:
        optimal = latency_ms <= threshold
        route_id = f"LR-{uuid.uuid4().hex[:8]}"
        return LatencyAwareRoute(
            route_id=route_id,
            source=source,
            target=target,
            current_latency_ms=latency_ms,
            threshold_ms=threshold,
            optimal_path=optimal,
            alternative_regions=[] if optimal else ["fallback-region"],
        )
