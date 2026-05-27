"""operations/autoscaling/engine — singleton autoscaling engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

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


class AutoscalingEngine:
    """Singleton engine orchestrating all autoscaling capabilities."""

    _instance: AutoscalingEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.policy_engine = ScalingPolicyEngine()
        self.predictive = PredictiveScaler()
        self.cooldown = CooldownManager()
        self.api_scaler = APIScaler()
        self.sse_scaler = SSEScaler()
        self.worker_scaler = WorkerScaler()
        self.embedding_scaler = EmbeddingScaler()
        self.vendor_balancer = VendorBalancer()
        self.tenant_scaler = TenantAwareScaler()

    @classmethod
    def get_instance(cls) -> AutoscalingEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def evaluate(
        self,
        policy: ScalingPolicy | None = None,
        metrics: dict | None = None,
    ) -> AutoscalingReport:
        metrics = metrics or {}
        decisions: list[ScalingDecision] = []

        if policy is None:
            policy = self.policy_engine.create_policy()

        # API scaling
        for rule in policy.api_rules:
            if policy.cooldown and not self.cooldown.can_scale_up(policy.cooldown):
                continue
            queue_depth = metrics.get("api_queue_depth", 0)
            latency = metrics.get("api_latency_ms", 0.0)
            current = metrics.get("api_instances", rule.min_instances)
            decisions.append(self.api_scaler.evaluate(rule, current, queue_depth, latency))

        # SSE scaling
        for rule in policy.sse_rules:
            if policy.cooldown and not self.cooldown.can_scale_up(policy.cooldown):
                continue
            active = metrics.get("sse_active_connections", 0)
            drop = metrics.get("sse_drop_rate", 0.0)
            current = metrics.get("sse_connections", rule.min_connections)
            decisions.append(self.sse_scaler.evaluate(rule, current, active, drop))

        # Worker scaling
        for rule in policy.worker_rules:
            if policy.cooldown and not self.cooldown.can_scale_up(policy.cooldown):
                continue
            backlog = metrics.get("worker_backlog", 0)
            throughput = metrics.get("worker_throughput", 0)
            current = metrics.get("worker_count", rule.min_workers)
            decisions.append(self.worker_scaler.evaluate(rule, current, backlog, throughput))

        # Embedding scaling
        for rule in policy.embedding_rules:
            if policy.cooldown and not self.cooldown.can_scale_up(policy.cooldown):
                continue
            depth = metrics.get("embedding_queue_depth", 0)
            current = metrics.get("embedding_pipelines", rule.min_pipelines)
            decisions.append(self.embedding_scaler.evaluate(rule, current, depth))

        # Vendor balance
        vendor_config = self.vendor_balancer.configure()
        if metrics.get("vendor_distribution"):
            vendor_config = self.vendor_balancer.update_current(vendor_config, metrics["vendor_distribution"])

        # Tenant profiles
        tenant_data = metrics.get("tenants", [])
        tenant_profiles = [
            self.tenant_scaler.create_profile(
                tenant_id=t.get("id", f"tenant-{i}"),
                priority=t.get("priority", "normal"),
                min_instances=t.get("min_instances", 1),
                max_instances=t.get("max_instances", 5),
            )
            for i, t in enumerate(tenant_data)
        ]

        report_id = f"ASCALE-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        scale_ups = sum(1 for d in decisions if d.action == "scale_up")
        overall: str
        if not decisions:
            overall = "pending"
        elif scale_ups > 0:
            overall = "partial"
        else:
            overall = "applied"

        return AutoscalingReport(
            report_id=report_id,
            policy=policy,
            decisions=decisions,
            vendor_balance=vendor_config,
            tenant_profiles=tenant_profiles,
            summary=f"Evaluated {len(decisions)} scaling rules: {len([d for d in decisions if d.action != 'no_op'])} actions triggered",
            overall_result=overall,
        )
