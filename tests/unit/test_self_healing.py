"""tests/unit/test_self_healing.py — tests for self-healing engine"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from operations.self_healing.schemas import (
    CircuitBreakerConfig,
    HealingConfidence,
    HealingPlan,
    HealingTimelineStep,
    QueueMitigation,
    RecoveryAction,
    RetryOrchestration,
    RollbackStrategy,
    RunbookRecommendation,
    SelfHealingReport,
    SSEReconnectPlan,
    VendorSwitchAction,
)
from operations.self_healing.retry import RetryOrchestrator
from operations.self_healing.circuit import CircuitRecoveryManager
from operations.self_healing.degraded_mode import DegradedModeActivator
from operations.self_healing.vendor_fallback import VendorFallbackSwitcher
from operations.self_healing.sse_reconnect import SSEReconnectOrchestrator
from operations.self_healing.queue_mitigation import QueueMitigationPlanner
from operations.self_healing.runbook import RunbookRecommender
from operations.self_healing.confidence import ConfidenceScorer
from operations.self_healing.engine import SelfHealingEngine
from operations.self_healing.reporter import SelfHealingReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestSelfHealingSchemas:
    def test_retry_orchestration_defaults(self):
        ro = RetryOrchestration(plan_id="R1", target_service="api")
        assert ro.max_retries == 3
        assert ro.jitter is True
        assert ro.current_attempt == 0

    def test_circuit_breaker_defaults(self):
        cb = CircuitBreakerConfig(service_name="api")
        assert cb.state == "closed"
        assert cb.failure_count == 0
        assert cb.failure_threshold == 5

    def test_healing_plan_defaults(self):
        hp = HealingPlan(plan_id="HP1", incident_id="INC1")
        assert hp.actions == []
        assert hp.human_approval_required is True

    def test_self_healing_report_version(self):
        report = SelfHealingReport(report_id="SHR-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Retry
# ---------------------------------------------------------------------------

class TestRetryOrchestrator:
    def test_plan(self):
        orch = RetryOrchestrator()
        plan = orch.plan("api", max_retries=5)
        assert plan.target_service == "api"
        assert plan.max_retries == 5

    def test_next_delay_increases(self):
        orch = RetryOrchestrator()
        plan = orch.plan("api")
        d1 = orch.next_delay(plan)
        d2 = orch.next_delay(plan)
        assert d2 > d1

    def test_to_action(self):
        orch = RetryOrchestrator()
        plan = orch.plan("api")
        action = orch.to_action(plan, order=1, trace_id="TRACE-1")
        assert action.action_type == "retry"
        assert action.trace_id == "TRACE-1"
        assert action.rollback_strategy is not None


# ---------------------------------------------------------------------------
# Circuit
# ---------------------------------------------------------------------------

class TestCircuitRecoveryManager:
    def test_configure(self):
        mgr = CircuitRecoveryManager()
        cfg = mgr.configure("api", failure_threshold=3)
        assert cfg.service_name == "api"
        assert cfg.failure_threshold == 3

    def test_trip(self):
        mgr = CircuitRecoveryManager()
        cfg = mgr.configure("api", failure_threshold=2)
        mgr.trip(cfg)
        assert cfg.failure_count == 1
        assert cfg.state == "closed"
        mgr.trip(cfg)
        assert cfg.state == "open"

    def test_attempt_recovery(self):
        mgr = CircuitRecoveryManager()
        cfg = mgr.configure("api", failure_threshold=1)
        mgr.trip(cfg)
        assert cfg.state == "open"
        mgr.attempt_recovery(cfg)
        assert cfg.state == "half_open"

    def test_close(self):
        mgr = CircuitRecoveryManager()
        cfg = mgr.configure("api", failure_threshold=1)
        mgr.trip(cfg)
        mgr.attempt_recovery(cfg)
        mgr.close(cfg)
        assert cfg.state == "closed"
        assert cfg.failure_count == 0

    def test_to_action(self):
        mgr = CircuitRecoveryManager()
        cfg = mgr.configure("api")
        action = mgr.to_action(cfg, trace_id="TRACE-1")
        assert action.action_type == "circuit_breaker"
        assert action.rollback_strategy is not None


# ---------------------------------------------------------------------------
# Degraded Mode
# ---------------------------------------------------------------------------

class TestDegradedModeActivator:
    def test_activate(self):
        activator = DegradedModeActivator()
        action = activator.activate("high latency", ["orchestrator"])
        assert action.action_type == "degraded_mode"
        assert action.human_approval_required is True
        assert action.rollback_strategy is not None

    def test_restore(self):
        activator = DegradedModeActivator()
        original = activator.activate("high latency", ["orchestrator"])
        restore = activator.restore(original)
        assert restore.action_type == "degraded_mode"
        assert restore.parameters["action"] == "restore"


# ---------------------------------------------------------------------------
# Vendor Fallback
# ---------------------------------------------------------------------------

class TestVendorFallbackSwitcher:
    def test_switch(self):
        switcher = VendorFallbackSwitcher()
        action = switcher.switch("anthropic", "timeout", trace_id="T1")
        assert action.from_vendor == "anthropic"
        assert action.to_vendor == "openai"
        assert action.rollback_vendor == "anthropic"

    def test_to_action(self):
        switcher = VendorFallbackSwitcher()
        switch = switcher.switch("openai", "error")
        action = switcher.to_action(switch)
        assert action.action_type == "vendor_switch"
        assert action.rollback_strategy is not None


# ---------------------------------------------------------------------------
# SSE Reconnect
# ---------------------------------------------------------------------------

class TestSSEReconnectOrchestrator:
    def test_plan(self):
        orch = SSEReconnectOrchestrator()
        plan = orch.plan("conn-001", max_reconnect_attempts=3)
        assert plan.connection_id == "conn-001"
        assert len(plan.steps) == 3
        assert plan.deterministic is True

    def test_to_action(self):
        orch = SSEReconnectOrchestrator()
        plan = orch.plan("conn-001")
        action = orch.to_action(plan, trace_id="T1")
        assert action.action_type == "sse_reconnect"
        assert action.rollback_strategy is not None


# ---------------------------------------------------------------------------
# Queue Mitigation
# ---------------------------------------------------------------------------

class TestQueueMitigationPlanner:
    def test_plan_high_depth(self):
        planner = QueueMitigationPlanner()
        mit = planner.plan("main-queue", current_depth=2000)
        assert "scale_consumers" in mit.actions
        assert "throttle_producers" in mit.actions

    def test_plan_low_depth(self):
        planner = QueueMitigationPlanner()
        mit = planner.plan("main-queue", current_depth=50)
        assert "monitor" in mit.actions

    def test_to_action(self):
        planner = QueueMitigationPlanner()
        mit = planner.plan("main-queue", current_depth=2000)
        action = planner.to_action(mit, trace_id="T1")
        assert action.action_type == "queue_mitigate"


# ---------------------------------------------------------------------------
# Runbook
# ---------------------------------------------------------------------------

class TestRunbookRecommender:
    def test_exact_match(self):
        recommender = RunbookRecommender()
        rec = recommender.recommend("sse_disconnect")
        assert rec.confidence == 1.0
        assert "SSE" in rec.runbook_name

    def test_partial_match(self):
        recommender = RunbookRecommender()
        rec = recommender.recommend("timeout_issue")
        assert rec.confidence >= 0.3

    def test_no_match(self):
        recommender = RunbookRecommender()
        rec = recommender.recommend("unknown_symptom_xyz")
        assert rec.confidence == 0.3
        assert "Generic" in rec.runbook_name

    def test_to_action(self):
        recommender = RunbookRecommender()
        rec = recommender.recommend("llm_timeout")
        action = recommender.to_action(rec, trace_id="T1")
        assert action.action_type == "runbook"


# ---------------------------------------------------------------------------
# Confidence
# ---------------------------------------------------------------------------

class TestConfidenceScorer:
    def test_empty_history(self):
        scorer = ConfidenceScorer()
        conf = scorer.score()
        assert conf.confidence_score == 0.5

    def test_perfect_history(self):
        scorer = ConfidenceScorer()
        conf = scorer.score(historical_attempts=10, historical_successes=10)
        assert conf.historical_success_rate == 1.0
        assert conf.confidence_score == 1.0

    def test_all_failed(self):
        scorer = ConfidenceScorer()
        conf = scorer.score(historical_attempts=10, historical_successes=0)
        assert conf.historical_success_rate == 0.0
        assert conf.confidence_score == 0.0


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestSelfHealingEngine:
    def test_singleton(self):
        e1 = SelfHealingEngine.get_instance()
        e2 = SelfHealingEngine.get_instance()
        assert e1 is e2
        SelfHealingEngine.reset_instance()

    def test_diagnose_and_heal(self):
        engine = SelfHealingEngine()
        report = engine.diagnose_and_heal(
            incident_id="INC-TEST",
            symptoms=["vendor_timeout", "sse_disconnect"],
        )
        assert isinstance(report, SelfHealingReport)
        assert report.report_id.startswith("HEAL-")
        assert report.healing_plan is not None
        assert len(report.healing_plan.actions) >= 2
        SelfHealingEngine.reset_instance()

    def test_all_symptoms(self):
        engine = SelfHealingEngine()
        report = engine.diagnose_and_heal(
            incident_id="INC-ALL",
            symptoms=["timeout", "circuit_open", "sse_disconnect", "vendor_failover", "degradation", "queue_congestion"],
            context={"queue_depth": 2000},
        )
        assert report.healing_plan is not None
        assert len(report.healing_plan.actions) > 0
        SelfHealingEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestSelfHealingReporter:
    def test_export_json(self):
        report = SelfHealingReport(report_id="SHR-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SelfHealingReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "SHR-TEST-001"

    def test_export_markdown(self):
        report = SelfHealingReport(
            report_id="SHR-TEST-002",
            summary="All actions executed successfully.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SelfHealingReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "SHR-TEST-002" in content
            assert "All actions executed" in content
