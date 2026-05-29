"""tests/unit/test_autoscaling.py — tests for adaptive autoscaling engine"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from operations.autoscaling.schemas import (
    APIScalingRule,
    AutoscalingReport,
    CooldownConfig,
    EmbeddingPipelineRule,
    ScalingDecision,
    ScalingPolicy,
    SSEScalingRule,
    TenantAwareScaling,
    VendorLoadBalancer,
    WorkerScalingRule,
)
from operations.autoscaling.policy import ScalingPolicyEngine
from operations.autoscaling.predictive import PredictiveScaler
from operations.autoscaling.cooldown import CooldownManager
from operations.autoscaling.api_scaling import APIScaler
from operations.autoscaling.sse_scaling import SSEScaler
from operations.autoscaling.worker_scaling import WorkerScaler
from operations.autoscaling.embedding_scaling import EmbeddingScaler
from operations.autoscaling.vendor_balancer import VendorBalancer
from operations.autoscaling.tenant_scaling import TenantAwareScaler
from operations.autoscaling.engine import AutoscalingEngine
from operations.autoscaling.reporter import AutoscalingReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestAutoscalingSchemas:
    def test_api_scaling_rule_defaults(self):
        rule = APIScalingRule(rule_id="R1", target_service="api")
        assert rule.min_instances == 1
        assert rule.max_instances == 10
        assert rule.queue_depth_threshold == 100
        assert rule.scale_increment == 1

    def test_sse_scaling_rule_defaults(self):
        rule = SSEScalingRule(rule_id="R1", target_service="sse")
        assert rule.min_connections == 10
        assert rule.max_connections == 1000
        assert rule.drop_rate_threshold == 0.05

    def test_worker_scaling_rule_defaults(self):
        rule = WorkerScalingRule(rule_id="R1", target_service="worker")
        assert rule.min_workers == 1
        assert rule.max_workers == 20
        assert rule.backlog_threshold == 50

    def test_embedding_pipeline_rule_defaults(self):
        rule = EmbeddingPipelineRule(rule_id="R1", target_pipeline="embed")
        assert rule.min_pipelines == 1
        assert rule.max_pipelines == 5

    def test_scaling_policy_defaults(self):
        policy = ScalingPolicy(policy_id="P1")
        assert policy.api_rules == []
        assert policy.approval_required is True

    def test_scaling_decision_fields(self):
        d = ScalingDecision(decision_id="D1", rule_id="R1", action="scale_up", target="api", current_count=2, desired_count=4)
        assert d.action == "scale_up"
        assert d.approval_gated is True
        assert d.approved is False

    def test_autoscaling_report_version(self):
        report = AutoscalingReport(report_id="AR-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Policy
# ---------------------------------------------------------------------------

class TestScalingPolicyEngine:
    def test_create_policy(self):
        engine = ScalingPolicyEngine()
        policy = engine.create_policy()
        assert policy.policy_id.startswith("policy-")
        assert policy.api_rules == []

    def test_add_api_rule(self):
        engine = ScalingPolicyEngine()
        policy = engine.create_policy()
        rule = APIScalingRule(rule_id="R1", target_service="api")
        engine.add_api_rule(policy, rule)
        assert len(policy.api_rules) == 1

    def test_check_cooldown_no_config(self):
        engine = ScalingPolicyEngine()
        policy = engine.create_policy()
        assert engine.check_cooldown(policy, "scale_up") is True

    def test_check_cooldown_with_config(self):
        engine = ScalingPolicyEngine()
        cooldown = CooldownConfig(config_id="C1")
        policy = engine.create_policy(cooldown=cooldown)
        assert engine.check_cooldown(policy, "scale_up") is True


# ---------------------------------------------------------------------------
# Predictive
# ---------------------------------------------------------------------------

class TestPredictiveScaler:
    def test_noop_with_insufficient_data(self):
        scaler = PredictiveScaler()
        decision = scaler.predict("api", current_count=3)
        assert decision.action == "no_op"
        assert "Insufficient" in decision.reason

    def test_scale_up_on_rising_trend(self):
        scaler = PredictiveScaler()
        decision = scaler.predict("api", current_count=3, historical_load=[0.5, 0.6, 0.7, 0.8, 0.9])
        assert decision.action == "scale_up"

    def test_scale_down_on_falling_trend(self):
        scaler = PredictiveScaler()
        decision = scaler.predict("api", current_count=5, historical_load=[0.9, 0.8, 0.7, 0.6, 0.5])
        assert decision.action == "scale_down"

    def test_noop_on_stable_trend(self):
        scaler = PredictiveScaler()
        decision = scaler.predict("api", current_count=3, historical_load=[0.5, 0.5, 0.5, 0.5, 0.5])
        assert decision.action == "no_op"


# ---------------------------------------------------------------------------
# Cooldown
# ---------------------------------------------------------------------------

class TestCooldownManager:
    def test_create(self):
        mgr = CooldownManager()
        cfg = mgr.create(scale_up_cooldown_seconds=120, scale_down_cooldown_seconds=240)
        assert cfg.scale_up_cooldown_seconds == 120
        assert cfg.scale_down_cooldown_seconds == 240

    def test_can_scale_up_when_no_history(self):
        mgr = CooldownManager()
        cfg = mgr.create()
        assert mgr.can_scale_up(cfg) is True

    def test_can_scale_down_when_no_history(self):
        mgr = CooldownManager()
        cfg = mgr.create()
        assert mgr.can_scale_down(cfg) is True

    def test_record_and_remaining(self):
        mgr = CooldownManager()
        cfg = mgr.create(scale_up_cooldown_seconds=300)
        mgr.record_scale_up(cfg)
        remaining = mgr.remaining_cooldown_up(cfg)
        assert remaining > 0
        assert remaining <= 300


# ---------------------------------------------------------------------------
# API Scaler
# ---------------------------------------------------------------------------

class TestAPIScaler:
    def test_scale_up_high_queue(self):
        scaler = APIScaler()
        rule = APIScalingRule(rule_id="R1", target_service="api")
        decision = scaler.evaluate(rule, current_instances=2, queue_depth=200)
        assert decision.action == "scale_up"
        assert decision.desired_count == 3

    def test_noop_at_max(self):
        scaler = APIScaler()
        rule = APIScalingRule(rule_id="R1", target_service="api", max_instances=3)
        decision = scaler.evaluate(rule, current_instances=3, queue_depth=200)
        assert decision.action == "no_op"

    def test_scale_down_low_load(self):
        scaler = APIScaler()
        rule = APIScalingRule(rule_id="R1", target_service="api")
        decision = scaler.evaluate(rule, current_instances=3, queue_depth=10, avg_latency_ms=50)
        assert decision.action == "scale_down"

    def test_noop_normal_range(self):
        scaler = APIScaler()
        rule = APIScalingRule(rule_id="R1", target_service="api")
        decision = scaler.evaluate(rule, current_instances=3, queue_depth=50, avg_latency_ms=200)
        assert decision.action == "no_op"

    def test_noop_at_min(self):
        scaler = APIScaler()
        rule = APIScalingRule(rule_id="R1", target_service="api", min_instances=1)
        decision = scaler.evaluate(rule, current_instances=1, queue_depth=10, avg_latency_ms=50)
        assert decision.action == "no_op"


# ---------------------------------------------------------------------------
# SSE Scaler
# ---------------------------------------------------------------------------

class TestSSEScaler:
    def test_scale_up_high_connections(self):
        scaler = SSEScaler()
        rule = SSEScalingRule(rule_id="R1", target_service="sse")
        decision = scaler.evaluate(rule, current_connections=100, active_connections=600)
        assert decision.action == "scale_up"

    def test_scale_up_high_drop_rate(self):
        scaler = SSEScaler()
        rule = SSEScalingRule(rule_id="R1", target_service="sse")
        decision = scaler.evaluate(rule, current_connections=100, drop_rate=0.1)
        assert decision.action == "scale_up"

    def test_noop_at_max(self):
        scaler = SSEScaler()
        rule = SSEScalingRule(rule_id="R1", target_service="sse", max_connections=200)
        decision = scaler.evaluate(rule, current_connections=200, active_connections=600)
        assert decision.action == "no_op"

    def test_noop_normal(self):
        scaler = SSEScaler()
        rule = SSEScalingRule(rule_id="R1", target_service="sse")
        decision = scaler.evaluate(rule, current_connections=100, active_connections=300)
        assert decision.action == "no_op"


# ---------------------------------------------------------------------------
# Worker Scaler
# ---------------------------------------------------------------------------

class TestWorkerScaler:
    def test_scale_up_high_backlog(self):
        scaler = WorkerScaler()
        rule = WorkerScalingRule(rule_id="R1", target_service="worker")
        decision = scaler.evaluate(rule, current_workers=3, backlog_depth=100)
        assert decision.action == "scale_up"

    def test_scale_up_low_throughput(self):
        scaler = WorkerScaler()
        rule = WorkerScalingRule(rule_id="R1", target_service="worker")
        decision = scaler.evaluate(rule, current_workers=3, current_throughput=50)
        assert decision.action == "scale_up"

    def test_scale_down_healthy(self):
        scaler = WorkerScaler()
        rule = WorkerScalingRule(rule_id="R1", target_service="worker")
        decision = scaler.evaluate(rule, current_workers=5, backlog_depth=5, current_throughput=300)
        assert decision.action == "scale_down"


# ---------------------------------------------------------------------------
# Embedding Scaler
# ---------------------------------------------------------------------------

class TestEmbeddingScaler:
    def test_scale_up_high_queue(self):
        scaler = EmbeddingScaler()
        rule = EmbeddingPipelineRule(rule_id="R1", target_pipeline="embed")
        decision = scaler.evaluate(rule, current_pipelines=2, queue_depth=300)
        assert decision.action == "scale_up"

    def test_scale_down_low_queue(self):
        scaler = EmbeddingScaler()
        rule = EmbeddingPipelineRule(rule_id="R1", target_pipeline="embed")
        decision = scaler.evaluate(rule, current_pipelines=3, queue_depth=30)
        assert decision.action == "scale_down"

    def test_noop_at_max(self):
        scaler = EmbeddingScaler()
        rule = EmbeddingPipelineRule(rule_id="R1", target_pipeline="embed", max_pipelines=3)
        decision = scaler.evaluate(rule, current_pipelines=3, queue_depth=300)
        assert decision.action == "no_op"


# ---------------------------------------------------------------------------
# Vendor Balancer
# ---------------------------------------------------------------------------

class TestVendorLoadBalancer:
    def test_configure(self):
        balancer = VendorBalancer()
        config = balancer.configure(vendors=["anthropic", "openai"])
        assert len(config.vendors) == 2

    def test_needs_rebalance_empty_current(self):
        balancer = VendorBalancer()
        config = balancer.configure(vendors=["anthropic", "openai"])
        assert balancer.needs_rebalance(config) is True

    def test_needs_rebalance_within_threshold(self):
        balancer = VendorBalancer()
        config = balancer.configure(
            vendors=["anthropic", "openai"],
            target_distribution={"anthropic": 0.5, "openai": 0.5},
        )
        config.current_distribution = {"anthropic": 0.52, "openai": 0.48}
        assert balancer.needs_rebalance(config) is False

    def test_rebalance_plan(self):
        balancer = VendorBalancer()
        config = balancer.configure(
            vendors=["anthropic", "openai"],
            target_distribution={"anthropic": 0.5, "openai": 0.5},
        )
        config.current_distribution = {"anthropic": 0.8, "openai": 0.2}
        plan = balancer.rebalance_plan(config)
        assert plan["anthropic"] < 0.8


# ---------------------------------------------------------------------------
# Tenant Scaler
# ---------------------------------------------------------------------------

class TestTenantAwareScaler:
    def test_create_profile(self):
        scaler = TenantAwareScaler()
        profile = scaler.create_profile("tenant-1", priority="high")
        assert profile.tenant_id == "tenant-1"
        assert profile.priority == "high"

    def test_priority_score(self):
        scaler = TenantAwareScaler()
        assert scaler.priority_score(scaler.create_profile("t1", priority="critical")) > scaler.priority_score(scaler.create_profile("t2", priority="low"))

    def test_sort_by_priority(self):
        scaler = TenantAwareScaler()
        profiles = [
            scaler.create_profile("t1", priority="low"),
            scaler.create_profile("t2", priority="critical"),
            scaler.create_profile("t3", priority="high"),
        ]
        sorted_profiles = scaler.sort_by_priority(profiles)
        assert sorted_profiles[0].tenant_id == "t2"

    def test_allocate_resources(self):
        scaler = TenantAwareScaler()
        profiles = [
            scaler.create_profile("critical-tenant", priority="critical", min_instances=3, max_instances=10),
            scaler.create_profile("normal-tenant", priority="normal", min_instances=1, max_instances=5),
        ]
        alloc = scaler.allocate_resources(profiles, total_instances=10)
        assert alloc["critical-tenant"] >= 3


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestAutoscalingEngine:
    def test_singleton(self):
        e1 = AutoscalingEngine.get_instance()
        e2 = AutoscalingEngine.get_instance()
        assert e1 is e2
        AutoscalingEngine.reset_instance()

    def test_evaluate_empty(self):
        engine = AutoscalingEngine()
        report = engine.evaluate()
        assert isinstance(report, AutoscalingReport)
        assert report.overall_result == "pending"
        AutoscalingEngine.reset_instance()

    def test_evaluate_with_metrics(self):
        engine = AutoscalingEngine()
        policy = engine.policy_engine.create_policy()
        api_rule = APIScalingRule(rule_id="R1", target_service="api")
        engine.policy_engine.add_api_rule(policy, api_rule)
        report = engine.evaluate(policy=policy, metrics={"api_queue_depth": 200, "api_instances": 2, "api_latency_ms": 100})
        assert len(report.decisions) > 0
        AutoscalingEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestAutoscalingReporter:
    def test_export_json(self):
        report = AutoscalingReport(report_id="AS-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AutoscalingReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "AS-TEST-001"

    def test_export_markdown(self):
        report = AutoscalingReport(
            report_id="AS-TEST-002",
            summary="Scaling evaluation complete.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AutoscalingReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "AS-TEST-002" in content
            assert "Scaling evaluation" in content
