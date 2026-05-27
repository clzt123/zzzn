"""federation/regions/engine — singleton multi-region orchestration engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any

from federation.regions.schemas import (
    CrossRegionReplay,
    DataResidencyPolicy,
    LatencyAwareRoute,
    RegionConfig,
    RegionFailoverPlan,
    RegionHealth,
    RegionIsolationPolicy,
    RegionOrchestrationReport,
    RegionalRoutingRule,
    TraceContinuityProof,
)
from federation.regions.config import RegionConfigManager
from federation.regions.failover import RegionFailoverOrchestrator
from federation.regions.isolation import RegionIsolator
from federation.regions.replay import CrossRegionReplayer
from federation.regions.routing import RegionalRouter
from federation.regions.trace_continuity import TraceContinuityVerifier


class RegionOrchestrationEngine:
    """Singleton engine that orchestrates all multi-region capabilities."""

    _instance: RegionOrchestrationEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.config = RegionConfigManager()
        self.failover = RegionFailoverOrchestrator()
        self.isolator = RegionIsolator()
        self.replayer = CrossRegionReplayer()
        self.router = RegionalRouter()
        self.verifier = TraceContinuityVerifier()

    @classmethod
    def get_instance(cls) -> RegionOrchestrationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def _process_regions(self, data: dict[str, Any]) -> list[RegionConfig]:
        regions: list[RegionConfig] = []
        for r in data.get("regions", []):
            cfg = self.config.register(
                region_name=r.get("name", "unknown"),
                priority=r.get("priority", "secondary"),
                endpoints=r.get("endpoints", {}),
                data_residency_zones=r.get("data_residency_zones", []),
            )
            regions.append(cfg)
        return regions

    def _process_health(self, data: dict[str, Any], regions: list[RegionConfig]) -> list[RegionHealth]:
        snapshots: list[RegionHealth] = []
        for h in data.get("health", []):
            for region in regions:
                if region.region_name == h.get("region"):
                    snapshots.append(RegionHealth(
                        health_id=f"RH-{uuid.uuid4().hex[:8]}",
                        region_id=region.region_id,
                        status=h.get("status", "healthy"),  # type: ignore[arg-type]
                        latency_ms=h.get("latency_ms", 0.0),
                        active_connections=h.get("active_connections", 0),
                        error_rate=h.get("error_rate", 0.0),
                    ))
        return snapshots

    def _process_failover(self, data: dict[str, Any]) -> list[RegionFailoverPlan]:
        plans: list[RegionFailoverPlan] = []
        for fo in data.get("failovers", []):
            plan = self.failover.plan_failover(
                source_region=fo.get("source", ""),
                target_region=fo.get("target", ""),
                triggers=fo.get("triggers"),
                steps=fo.get("steps"),
            )
            plans.append(plan)
        return plans

    def _process_replays(self, data: dict[str, Any]) -> list[CrossRegionReplay]:
        replays: list[CrossRegionReplay] = []
        for rp in data.get("replays", []):
            r = self.replayer.replay(
                source_region=rp.get("source", ""),
                target_region=rp.get("target", ""),
                event_ids=rp.get("event_ids", []),
            )
            replays.append(r)
        return replays

    def _process_routing(self, data: dict[str, Any]) -> list[RegionalRoutingRule]:
        rules: list[RegionalRoutingRule] = []
        for rt in data.get("routing_rules", []):
            rule = RegionalRoutingRule(
                rule_id=f"RR-{uuid.uuid4().hex[:8]}",
                source_region=rt.get("source", ""),
                target_region=rt.get("target", ""),
                rule_type=rt.get("rule_type", "latency"),  # type: ignore[arg-type]
                priority=rt.get("priority", 0),
                conditions=rt.get("conditions", {}),
            )
            self.router.add_rule(rule)
            rules.append(rule)
        return rules

    def _process_residency(self, data: dict[str, Any]) -> list[DataResidencyPolicy]:
        policies: list[DataResidencyPolicy] = []
        for rp in data.get("residency", []):
            policies.append(DataResidencyPolicy(
                policy_id=f"DR-{uuid.uuid4().hex[:8]}",
                region_id=rp.get("region_id", ""),
                data_types=rp.get("data_types", []),
                residency_required=rp.get("residency_required", True),
                allowed_transfer_regions=rp.get("allowed_transfer_regions", []),
                encryption_required=rp.get("encryption_required", True),
            ))
        return policies

    def _process_latency(self, data: dict[str, Any]) -> list[LatencyAwareRoute]:
        routes: list[LatencyAwareRoute] = []
        for lr in data.get("latency_routes", []):
            route = self.router.latency_route(
                source=lr.get("source", ""),
                target=lr.get("target", ""),
                latency_ms=lr.get("latency_ms", 0.0),
                threshold=lr.get("threshold", 100.0),
            )
            routes.append(route)
        return routes

    def orchestrate(self, data: dict[str, Any] | None = None) -> RegionOrchestrationReport:
        data = data or {}

        regions = self._process_regions(data)
        health = self._process_health(data, regions)
        failover_plans = self._process_failover(data)
        replays = self._process_replays(data)
        routing_rules = self._process_routing(data)
        residency = self._process_residency(data)
        latency_routes = self._process_latency(data)
        isolation_policies: list[RegionIsolationPolicy] = []
        trace_proofs: list[TraceContinuityProof] = []

        # Determine overall health from health snapshots
        statuses = [h.status for h in health]
        if not statuses:
            overall_health = "unknown"
        elif all(s == "healthy" for s in statuses):
            overall_health = "healthy"
        elif "down" in statuses or "isolated" in statuses:
            overall_health = "critical"
        else:
            overall_health = "degraded"

        report_id = f"RO-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return RegionOrchestrationReport(
            report_id=report_id,
            regions=regions,
            health_snapshots=health,
            failover_plans=failover_plans,
            replays=replays,
            routing_rules=routing_rules,
            residency_policies=residency,
            latency_routes=latency_routes,
            isolation_policies=isolation_policies,
            trace_proofs=trace_proofs,
            summary=f"Orchestrated {len(regions)} regions, {len(health)} health snapshots, overall health: {overall_health}",
            overall_health=overall_health,
        )
