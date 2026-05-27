"""tests/unit/test_ai_capability_network.py — tests for AI capability network"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from ai_network.schemas import (
    ModelRoute,
    VendorFederationConfig,
    AdaptiveModelSelection,
    WorkloadAwareInferenceRoute,
    RegionalInferenceFallback,
    CapabilityAwareOrchestration,
    RoutingExplanation,
    DeterministicRouteReplay,
    VendorIsolationPolicy,
    AICapabilityNetworkReport,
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
from ai_network.engine import AICapabilityNetworkEngine
from ai_network.reporter import AICapabilityNetworkReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestAICapabilityNetworkSchemas:
    def test_model_route_defaults(self):
        mr = ModelRoute(route_id="R1")
        assert mr.capability == "chat"
        assert mr.active is True

    def test_vendor_federation_config(self):
        vc = VendorFederationConfig(config_id="C1")
        assert vc.load_balance_strategy == "capability_weighted"

    def test_report_version(self):
        report = AICapabilityNetworkReport(report_id="AIN-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

class TestMultiModelRouter:
    def test_register_and_resolve(self):
        router = MultiModelRouter()
        router.register_route("claude", "anthropic", capability="chat", priority=10)
        router.register_route("gpt", "openai", capability="chat", priority=5)
        result = router.resolve(capability="chat")
        assert result is not None
        assert result.vendor == "anthropic"

    def test_resolve_no_match(self):
        router = MultiModelRouter()
        result = router.resolve(capability="vision")
        assert result is None

    def test_cheapest(self):
        router = MultiModelRouter()
        router.register_route("expensive", "vendor-a", capability="chat", cost_per_1k=0.10)
        router.register_route("cheap", "vendor-b", capability="chat", cost_per_1k=0.01)
        result = router.cheapest(capability="chat")
        assert result is not None
        assert result.model_name == "cheap"


# ---------------------------------------------------------------------------
# Vendor Federation
# ---------------------------------------------------------------------------

class TestVendorFederator:
    def test_configure_and_fallback(self):
        fed = VendorFederator()
        config = fed.configure(["anthropic", "openai", "google"], primary="anthropic")
        fb = fed.get_fallback(config.config_id, "anthropic")
        assert fb == "openai"

    def test_fallback_last_vendor(self):
        fed = VendorFederator()
        config = fed.configure(["anthropic", "openai"], primary="anthropic")
        fb = fed.get_fallback(config.config_id, "openai")
        assert fb is None


# ---------------------------------------------------------------------------
# Adaptive Selection
# ---------------------------------------------------------------------------

class TestAdaptiveModelSelector:
    def test_select_best(self):
        selector = AdaptiveModelSelector()
        selector.register_model_capability("claude", "anthropic", {"code_gen": 0.95, "chat": 0.90})
        selector.register_model_capability("gpt", "openai", {"code_gen": 0.88, "chat": 0.87})
        result = selector.select("code_gen")
        assert result.selected_vendor == "anthropic"
        assert result.selected_model == "claude"


# ---------------------------------------------------------------------------
# Workload Routing
# ---------------------------------------------------------------------------

class TestWorkloadAwareRouter:
    def test_route_and_resolve(self):
        wr = WorkloadAwareRouter()
        wr.route("code-review", "claude", "anthropic")
        result = wr.resolve("code-review")
        assert result is not None
        assert result.routed_model == "claude"


# ---------------------------------------------------------------------------
# Regional Fallback
# ---------------------------------------------------------------------------

class TestRegionalInferenceFallback:
    def test_configure_and_get(self):
        mgr = RegionalInferenceFallbackManager()
        mgr.configure("us-east-1", "anthropic", "eu-west-1", "google")
        fb = mgr.get_fallback("us-east-1")
        assert fb is not None
        assert fb.fallback_vendor == "google"

    def test_test_failover(self):
        mgr = RegionalInferenceFallbackManager()
        fb = mgr.configure("us-east-1", "anthropic", "eu-west-1", "google")
        assert mgr.test_failover(fb.fallback_id)
        assert fb.failover_tested is True


# ---------------------------------------------------------------------------
# Capability Orchestration
# ---------------------------------------------------------------------------

class TestCapabilityAwareOrchestrator:
    def test_orchestrate(self):
        orch = CapabilityAwareOrchestrator()
        orch.register_capability("anthropic", "reasoning", 0.95)
        orch.register_capability("openai", "reasoning", 0.70)
        result = orch.orchestrate("analyze", "reasoning")
        assert result.selected_vendor == "anthropic"

    def test_best_vendor(self):
        orch = CapabilityAwareOrchestrator()
        orch.register_capability("anthropic", "chat", 0.90)
        orch.register_capability("openai", "chat", 0.87)
        assert orch.best_vendor("chat") == "anthropic"


# ---------------------------------------------------------------------------
# Routing Explanation
# ---------------------------------------------------------------------------

class TestRoutingExplainer:
    def test_explain(self):
        exp = RoutingExplainer()
        result = exp.explain("route-1", {"latency": 0.3, "capability": 0.5, "cost": 0.2})
        assert result.primary_factor == "capability"
        assert result.confidence > 0


# ---------------------------------------------------------------------------
# Route Replay
# ---------------------------------------------------------------------------

class TestDeterministicRouteReplayer:
    def test_record_and_replay(self):
        rep = DeterministicRouteReplayer()
        params = {"model": "claude", "capability": "chat"}
        rec = rep.record("route-1", params)
        assert rep.replay(rec.replay_id, params) is True

    def test_replay_mismatch(self):
        rep = DeterministicRouteReplayer()
        rec = rep.record("route-1", {"model": "claude"})
        assert rep.replay(rec.replay_id, {"model": "gpt"}) is False


# ---------------------------------------------------------------------------
# Vendor Isolation
# ---------------------------------------------------------------------------

class TestVendorIsolator:
    def test_isolate_and_check(self):
        iso = VendorIsolator()
        iso.isolate("openai", "high error rate", level="full")
        assert iso.is_isolated("openai")
        assert not iso.is_isolated("anthropic")

    def test_restore(self):
        iso = VendorIsolator()
        policy = iso.isolate("openai", "errors")
        assert iso.restore(policy.isolation_id)
        assert not iso.is_isolated("openai")


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestAICapabilityNetworkEngine:
    def test_singleton(self):
        e1 = AICapabilityNetworkEngine.get_instance()
        e2 = AICapabilityNetworkEngine.get_instance()
        assert e1 is e2
        AICapabilityNetworkEngine.reset_instance()

    def test_route_empty(self):
        engine = AICapabilityNetworkEngine()
        report = engine.route()
        assert isinstance(report, AICapabilityNetworkReport)
        assert report.network_health == "unknown"
        AICapabilityNetworkEngine.reset_instance()

    def test_route_with_data(self):
        engine = AICapabilityNetworkEngine()
        report = engine.route(data={
            "routes": [
                {"model": "claude", "vendor": "anthropic", "capability": "chat", "priority": 10},
                {"model": "gpt", "vendor": "openai", "capability": "chat", "priority": 5},
            ],
            "vendor_configs": [
                {"vendors": ["anthropic", "openai"], "primary": "anthropic"},
            ],
            "vendor_capabilities": [
                {"vendor": "anthropic", "capabilities": {"chat": 0.9}},
            ],
            "orchestration_requests": [
                {"requirement": "chat task", "capability": "chat"},
            ],
        })
        assert len(report.routes) == 2
        assert len(report.vendor_configs) == 1
        assert len(report.orchestrations) == 1
        AICapabilityNetworkEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestAICapabilityNetworkReporter:
    def test_export_json(self):
        report = AICapabilityNetworkReport(report_id="AIN-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AICapabilityNetworkReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)

    def test_export_markdown(self):
        report = AICapabilityNetworkReport(report_id="AIN-TEST-002", summary="AI network test.")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AICapabilityNetworkReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
