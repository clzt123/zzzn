"""ai_network/engine — singleton AI capability network engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from ai_network.schemas import (
    AICapabilityNetworkReport,
    ModelRoute,
    VendorFederationConfig,
    AdaptiveModelSelection,
    WorkloadAwareInferenceRoute,
    RegionalInferenceFallback,
    CapabilityAwareOrchestration,
    RoutingExplanation,
    DeterministicRouteReplay,
    VendorIsolationPolicy,
)
from ai_network.router import MultiModelRouter
from ai_network.vendor_federation import VendorFederator
from ai_network.adaptive_selection import AdaptiveModelSelector
from ai_network.workload_routing import WorkloadAwareRouter
from ai_network.regional_fallback import RegionalInferenceFallbackManager
from ai_network.capability_orchestration import CapabilityAwareOrchestrator
from ai_network.routing_explanation import RoutingExplainer
from ai_network.route_replay import DeterministicRouteReplayer
from ai_network.vendor_isolation import VendorIsolator


class AICapabilityNetworkEngine:
    """Singleton engine composing all AI network capabilities."""

    _instance: AICapabilityNetworkEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.router = MultiModelRouter()
        self.vendor_federator = VendorFederator()
        self.selector = AdaptiveModelSelector()
        self.workload_router = WorkloadAwareRouter()
        self.fallback_mgr = RegionalInferenceFallbackManager()
        self.orchestrator = CapabilityAwareOrchestrator()
        self.explainer = RoutingExplainer()
        self.replayer = DeterministicRouteReplayer()
        self.isolator = VendorIsolator()

    @classmethod
    def get_instance(cls) -> AICapabilityNetworkEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def route(self, data: dict | None = None) -> AICapabilityNetworkReport:
        data = data or {}

        # Routes
        routes: list[ModelRoute] = []
        for r in data.get("routes", []):
            routes.append(self.router.register_route(
                model_name=r.get("model", "unknown"),
                vendor=r.get("vendor", "unknown"),
                capability=r.get("capability", "chat"),
                priority=r.get("priority", 0),
                cost_per_1k=r.get("cost_per_1k", 0.0),
                avg_latency_ms=r.get("avg_latency_ms", 0.0),
                region=r.get("region", ""),
            ))

        # Vendor configs
        vendor_configs: list[VendorFederationConfig] = []
        for vc in data.get("vendor_configs", []):
            vendor_configs.append(self.vendor_federator.configure(
                vendors=vc.get("vendors", []),
                primary=vc.get("primary", ""),
                fallback_order=vc.get("fallback_order"),
                strategy=vc.get("strategy", "capability_weighted"),
            ))

        # Adaptive selections
        selections: list[AdaptiveModelSelection] = []
        for sel in data.get("selections", []):
            selections.append(self.selector.select(
                workload_type=sel.get("workload_type", "chat"),
                available_models=sel.get("available_models"),
            ))

        # Workload routes
        workload_routes: list[WorkloadAwareInferenceRoute] = []
        for wr in data.get("workload_routes", []):
            workload_routes.append(self.workload_router.route(
                workload_signature=wr.get("signature", "unknown"),
                model=wr.get("model", ""),
                vendor=wr.get("vendor", ""),
            ))

        # Regional fallbacks
        fallbacks: list[RegionalInferenceFallback] = []
        for fb in data.get("regional_fallbacks", []):
            fallbacks.append(self.fallback_mgr.configure(
                primary_region=fb.get("primary_region", ""),
                primary_vendor=fb.get("primary_vendor", ""),
                fallback_region=fb.get("fallback_region", ""),
                fallback_vendor=fb.get("fallback_vendor", ""),
            ))

        # Capability orchestrations
        orchestrations: list[CapabilityAwareOrchestration] = []
        for cap in data.get("vendor_capabilities", []):
            vendor = cap.get("vendor", "")
            for cname, score in cap.get("capabilities", {}).items():
                self.orchestrator.register_capability(vendor, cname, float(score))
        for req in data.get("orchestration_requests", []):
            orchestrations.append(self.orchestrator.orchestrate(
                requirement=req.get("requirement", ""),
                required_capability=req.get("capability", ""),
            ))

        # Explanations
        explanations: list[RoutingExplanation] = []
        for exp in data.get("explanations", []):
            explanations.append(self.explainer.explain(
                route_id=exp.get("route_id", ""),
                decision_factors=exp.get("factors", {}),
            ))

        # Replays
        replays: list[DeterministicRouteReplay] = []
        for rep in data.get("replays", []):
            replays.append(self.replayer.record(
                route_id=rep.get("route_id", ""),
                input_params=rep.get("params", {}),
            ))

        # Isolations
        isolations: list[VendorIsolationPolicy] = []
        for iso in data.get("isolations", []):
            isolations.append(self.isolator.isolate(
                vendor=iso.get("vendor", ""),
                reason=iso.get("reason", ""),
                level=iso.get("level", "full"),
            ))

        report_id = f"AIN-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return AICapabilityNetworkReport(
            report_id=report_id,
            routes=routes,
            vendor_configs=vendor_configs,
            selections=selections,
            workload_routes=workload_routes,
            regional_fallbacks=fallbacks,
            orchestrations=orchestrations,
            explanations=explanations,
            replays=replays,
            isolations=isolations,
            summary=f"AI network with {len(routes)} routes, {len(vendor_configs)} vendor configs, {len(selections)} adaptive selections",
            network_health=self._compute_health(isolations, routes),
        )

    def _compute_health(
        self,
        isolations: list[VendorIsolationPolicy],
        routes: list[ModelRoute],
    ) -> str:
        active_isolations = sum(1 for i in isolations if i.isolation_level == "full")
        if active_isolations > 0:
            return "critical"
        active_routes = sum(1 for r in routes if r.active)
        if active_routes == 0 and routes:
            return "critical"
        partial_isolations = sum(1 for i in isolations if i.isolation_level not in ("none", "full"))
        if partial_isolations > 0:
            return "degraded"
        return "healthy" if routes else "unknown"
