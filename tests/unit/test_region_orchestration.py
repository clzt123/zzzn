"""tests/unit/test_region_orchestration.py — tests for multi-region orchestration layer"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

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
from federation.regions.engine import RegionOrchestrationEngine
from federation.regions.reporter import RegionOrchestrationReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestRegionSchemas:
    def test_region_config_defaults(self):
        rc = RegionConfig(region_id="r1", region_name="us-east-1")
        assert rc.priority == "secondary"
        assert rc.is_active is True
        assert rc.endpoints == {}
        assert rc.data_residency_zones == []

    def test_region_health_defaults_and_constraints(self):
        rh = RegionHealth(health_id="h1", region_id="r1")
        assert rh.__version__ == "1.0.0"
        assert rh.status == "healthy"
        assert rh.error_rate == 0.0
        # error_rate must be 0..1
        rh.error_rate = 0.5
        assert rh.error_rate == 0.5
        assert rh.active_connections == 0
        assert rh.last_heartbeat is not None

    def test_report_version(self):
        report = RegionOrchestrationReport(report_id="RO-TEST-001")
        assert report.__version__ == "1.0.0"
        assert report.overall_health == "unknown"
        assert report.regions == []


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

class TestRegionConfig:
    def test_register_and_get(self):
        mgr = RegionConfigManager()
        config = mgr.register("us-east-1", priority="primary", endpoints={"api": "https://api.example.com"})
        assert config.region_name == "us-east-1"
        assert config.priority == "primary"
        assert config.is_active is True

        retrieved = mgr.get(config.region_id)
        assert retrieved is not None
        assert retrieved.region_name == "us-east-1"

    def test_list_active_and_deactivate(self):
        mgr = RegionConfigManager()
        mgr.register("us-east-1", priority="primary")
        eu = mgr.register("eu-west-1")

        active = mgr.list_active()
        assert len(active) == 2

        mgr.deactivate(eu.region_id)
        active = mgr.list_active()
        assert len(active) == 1
        assert active[0].region_name == "us-east-1"


# ---------------------------------------------------------------------------
# Failover
# ---------------------------------------------------------------------------

class TestRegionFailover:
    def test_plan_failover(self):
        orch = RegionFailoverOrchestrator()
        plan = orch.plan_failover(
            source_region="us-east-1",
            target_region="eu-west-1",
            triggers=["health_check_failed"],
        )
        assert plan.source_region == "us-east-1"
        assert plan.target_region == "eu-west-1"
        assert plan.deterministic is True
        assert len(plan.steps) >= 4
        assert plan.steps[0]["action"] == "validate_target_health"

    def test_validate_plan(self):
        orch = RegionFailoverOrchestrator()
        valid_plan = orch.plan_failover("us-east-1", "eu-west-1")
        assert orch.validate_plan(valid_plan) is True

        # Same source and target should be invalid
        same_plan = orch.plan_failover("us-east-1", "us-east-1")
        assert orch.validate_plan(same_plan) is False


# ---------------------------------------------------------------------------
# Isolation
# ---------------------------------------------------------------------------

class TestRegionIsolation:
    def test_isolate_and_is_isolated(self):
        isolator = RegionIsolator()
        policy = isolator.isolate("region-1", reason="Latency spike", level="full")
        assert policy.region_id == "region-1"
        assert policy.isolation_level == "full"
        assert isolator.is_isolated("region-1") is True

    def test_restore_after_isolation(self):
        isolator = RegionIsolator()
        isolator.isolate("region-1", reason="Test isolation")
        assert isolator.is_isolated("region-1") is True

        policy = isolator.restore("region-1")
        assert policy.restored_at is not None
        assert isolator.is_isolated("region-1") is False


# ---------------------------------------------------------------------------
# Replay
# ---------------------------------------------------------------------------

class TestCrossRegionReplay:
    def test_replay_and_verify(self):
        replayer = CrossRegionReplayer()
        r = replayer.replay("us-east-1", "eu-west-1", ["evt-1", "evt-2"])
        assert r.replay_status == "completed"
        assert r.deterministic is True
        assert replayer.verify_replay(r) is True

        # Fetch by ID
        retrieved = replayer.get_status(r.replay_id)
        assert retrieved is not None
        assert retrieved.replay_status == "completed"


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------

class TestRegionalRouting:
    def test_resolve_highest_priority(self):
        router = RegionalRouter()
        r1 = RegionalRoutingRule(
            rule_id="RR-1", source_region="us", target_region="eu",
            rule_type="latency", priority=5,
        )
        r2 = RegionalRoutingRule(
            rule_id="RR-2", source_region="us", target_region="eu",
            rule_type="failover", priority=10,
        )
        router.add_rule(r1)
        router.add_rule(r2)

        resolved = router.resolve("us", "eu")
        assert resolved is not None
        assert resolved.rule_id == "RR-2"
        assert resolved.priority == 10

    def test_latency_route_optimal(self):
        router = RegionalRouter()
        route = router.latency_route("us", "eu", latency_ms=45.0, threshold=100.0)
        assert route.optimal_path is True
        assert route.alternative_regions == []

    def test_latency_route_non_optimal(self):
        router = RegionalRouter()
        route = router.latency_route("us", "eu", latency_ms=150.0, threshold=100.0)
        assert route.optimal_path is False
        assert len(route.alternative_regions) > 0


# ---------------------------------------------------------------------------
# Trace Continuity
# ---------------------------------------------------------------------------

class TestTraceContinuity:
    def test_record_and_verify(self):
        verifier = TraceContinuityVerifier()
        events = [{"id": "evt-1", "type": "request"}, {"id": "evt-2", "type": "response"}]
        proof = verifier.record("trace-001", "us", "eu", events)
        assert proof.continuity_verified is True
        assert len(proof.verification_hash) == 64  # SHA256

        assert verifier.verify(proof.proof_id) is True

    def test_verify_invalid_proof(self):
        verifier = TraceContinuityVerifier()
        assert verifier.verify("nonexistent") is False


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestRegionOrchestrationEngine:
    def test_singleton(self):
        e1 = RegionOrchestrationEngine.get_instance()
        e2 = RegionOrchestrationEngine.get_instance()
        assert e1 is e2
        RegionOrchestrationEngine.reset_instance()

    def test_orchestrate_with_data(self):
        engine = RegionOrchestrationEngine()
        report = engine.orchestrate(data={
            "regions": [
                {"name": "us-east-1", "priority": "primary"},
                {"name": "eu-west-1", "priority": "secondary"},
            ],
            "health": [
                {"region": "us-east-1", "status": "healthy", "latency_ms": 12.0},
                {"region": "eu-west-1", "status": "healthy", "latency_ms": 18.0},
            ],
            "failovers": [
                {"source": "us-east-1", "target": "eu-west-1"},
            ],
            "replays": [
                {"source": "us-east-1", "target": "eu-west-1", "event_ids": ["evt-1"]},
            ],
            "routing_rules": [
                {"source": "us", "target": "eu", "rule_type": "latency", "priority": 5},
            ],
            "residency": [
                {"region_id": "eu-west-1", "data_types": ["pii"]},
            ],
            "latency_routes": [
                {"source": "us", "target": "eu", "latency_ms": 45.0, "threshold": 100.0},
            ],
        })
        assert isinstance(report, RegionOrchestrationReport)
        assert len(report.regions) == 2
        assert len(report.health_snapshots) == 2
        assert len(report.failover_plans) == 1
        assert len(report.replays) == 1
        assert len(report.routing_rules) == 1
        assert len(report.residency_policies) == 1
        assert len(report.latency_routes) == 1
        assert report.overall_health == "healthy"
        RegionOrchestrationEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestRegionOrchestrationReporter:
    def test_export_json(self):
        report = RegionOrchestrationReport(report_id="RO-TEST-001", summary="Test report")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RegionOrchestrationReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "RO-TEST-001"
            assert data["summary"] == "Test report"

    def test_export_markdown(self):
        report = RegionOrchestrationReport(
            report_id="RO-TEST-002",
            summary="Orchestration test summary.",
            overall_health="healthy",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = RegionOrchestrationReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            content = path.encode("utf-8") if isinstance(path, str) else None
            content = open(path, "r", encoding="utf-8").read()
            assert "RO-TEST-002" in content
            assert "HEALTHY" in content
            assert "Orchestration test summary." in content
