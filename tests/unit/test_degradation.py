"""tests/unit/test_degradation.py — tests for autonomous degradation framework"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from operations.degradation.schemas import (
    DegradationPolicy,
    DegradationAction,
    DegradationState,
    DegradationReport,
    SSEGracefulDegradation,
    OrchestratorPartial,
    FallbackOnlyMode,
    LowCostInferenceMode,
    TenantPriorityRouting,
    EmergencySafeMode,
)
from operations.degradation.policy import DegradationPolicyRegistry
from operations.degradation.state_machine import DegradationStateMachine
from operations.degradation.sse_degradation import SSEGracefulDegrader
from operations.degradation.orchestrator_partial import OrchestratorPartialDisabler
from operations.degradation.fallback_mode import FallbackOnlyActivator
from operations.degradation.low_cost_mode import LowCostModeActivator
from operations.degradation.tenant_priority import TenantPriorityRouter
from operations.degradation.emergency_mode import EmergencySafeModeActivator
from operations.degradation.engine import DegradationEngine
from operations.degradation.reporter import DegradationReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestDegradationSchemas:
    def test_degradation_state_defaults(self):
        state = DegradationState(state_id="S1")
        assert state.current_state == "normal"
        assert state.revertible is True

    def test_degradation_policy_defaults(self):
        policy = DegradationPolicy(policy_id="P1")
        assert policy.auto_degrade is True
        assert policy.require_approval is True

    def test_degradation_action_defaults(self):
        action = DegradationAction(action_id="A1", action_type="restore", target="api")
        assert action.human_approval_required is True
        assert action.revertible is True

    def test_degradation_report_version(self):
        report = DegradationReport(report_id="DR-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Policy
# ---------------------------------------------------------------------------

class TestDegradationPolicyRegistry:
    def test_create(self):
        registry = DegradationPolicyRegistry()
        policy = registry.create(max_degradation_level=4)
        assert policy.max_degradation_level == 4

    def test_allows_state_empty(self):
        registry = DegradationPolicyRegistry()
        policy = registry.create()
        assert registry.allows_state(policy, "any_state") is True

    def test_allows_state_restricted(self):
        registry = DegradationPolicyRegistry()
        policy = registry.create(allowed_states=["degraded_sse", "low_cost"])
        assert registry.allows_state(policy, "degraded_sse") is True
        assert registry.allows_state(policy, "emergency_safe") is False


# ---------------------------------------------------------------------------
# State Machine
# ---------------------------------------------------------------------------

class TestDegradationStateMachine:
    def test_create_initial(self):
        sm = DegradationStateMachine()
        state = sm.create_initial()
        assert state.current_state == "normal"

    def test_valid_transition(self):
        sm = DegradationStateMachine()
        state = sm.create_initial()
        assert sm.can_transition(state, "degraded_sse") is True

    def test_invalid_transition(self):
        sm = DegradationStateMachine()
        state = DegradationState(state_id="S1", current_state="emergency_safe")
        assert sm.can_transition(state, "degraded_sse") is False

    def test_transition_changes_state(self):
        sm = DegradationStateMachine()
        state = sm.create_initial()
        new_state = sm.transition(state, "degraded_sse")
        assert new_state.current_state == "degraded_sse"
        assert new_state.previous_state == "normal"

    def test_restore(self):
        sm = DegradationStateMachine()
        state = DegradationState(state_id="S1", current_state="degraded_sse", previous_state="normal")
        restored = sm.restore(state)
        assert restored.current_state == "normal"


# ---------------------------------------------------------------------------
# SSE Degradation
# ---------------------------------------------------------------------------

class TestSSEGracefulDegrader:
    def test_configure(self):
        degrader = SSEGracefulDegrader()
        config = degrader.configure(max_reconnect_attempts=5)
        assert config.max_reconnect_attempts == 5

    def test_degrade(self):
        degrader = SSEGracefulDegrader()
        config = degrader.configure()
        action = degrader.degrade(config)
        assert action.action_type == "sse_degrade"
        assert action.human_approval_required is True

    def test_restore(self):
        degrader = SSEGracefulDegrader()
        action = degrader.restore()
        assert action.action_type == "restore"


# ---------------------------------------------------------------------------
# Orchestrator Partial
# ---------------------------------------------------------------------------

class TestOrchestratorPartialDisabler:
    def test_configure(self):
        disabler = OrchestratorPartialDisabler()
        config = disabler.configure(disable_components=["analytics"])
        assert "analytics" in config.disable_components

    def test_disable(self):
        disabler = OrchestratorPartialDisabler()
        config = disabler.configure(disable_components=["non_critical"])
        action = disabler.disable(config)
        assert action.action_type == "orchestrator_partial_disable"

    def test_restore(self):
        disabler = OrchestratorPartialDisabler()
        config = disabler.configure(disable_components=["analytics"])
        action = disabler.restore(config)
        assert action.action_type == "restore"


# ---------------------------------------------------------------------------
# Fallback Mode
# ---------------------------------------------------------------------------

class TestFallbackOnlyActivator:
    def test_configure(self):
        activator = FallbackOnlyActivator()
        config = activator.configure(fallback_vendor="anthropic")
        assert config.fallback_vendor == "anthropic"

    def test_activate(self):
        activator = FallbackOnlyActivator()
        config = activator.configure()
        action = activator.activate(config)
        assert action.action_type == "fallback_only"

    def test_restore(self):
        activator = FallbackOnlyActivator()
        config = activator.configure()
        action = activator.restore(config)
        assert action.action_type == "restore"


# ---------------------------------------------------------------------------
# Low Cost Mode
# ---------------------------------------------------------------------------

class TestLowCostModeActivator:
    def test_activate(self):
        activator = LowCostModeActivator()
        config = activator.configure(max_cost_per_1k_tokens=0.005)
        action = activator.activate(config)
        assert action.action_type == "low_cost_mode"

    def test_restore(self):
        activator = LowCostModeActivator()
        config = activator.configure()
        action = activator.restore(config)
        assert action.action_type == "restore"


# ---------------------------------------------------------------------------
# Tenant Priority
# ---------------------------------------------------------------------------

class TestTenantPriorityRouter:
    def test_configure(self):
        router = TenantPriorityRouter()
        config = router.configure(priority_order=["critical", "high"])
        assert config.priority_order == ["critical", "high"]

    def test_activate(self):
        router = TenantPriorityRouter()
        config = router.configure()
        action = router.activate(config)
        assert action.action_type == "tenant_priority_routing"

    def test_restore(self):
        router = TenantPriorityRouter()
        action = router.restore()
        assert action.action_type == "restore"


# ---------------------------------------------------------------------------
# Emergency Mode
# ---------------------------------------------------------------------------

class TestEmergencySafeModeActivator:
    def test_configure(self):
        activator = EmergencySafeModeActivator()
        config = activator.configure(auto_recovery_minutes=30)
        assert config.auto_recovery_minutes == 30

    def test_activate(self):
        activator = EmergencySafeModeActivator()
        config = activator.configure()
        action = activator.activate(config)
        assert action.action_type == "emergency_safe_mode"
        assert action.human_approval_required is False

    def test_restore(self):
        activator = EmergencySafeModeActivator()
        config = activator.configure()
        action = activator.restore(config)
        assert action.action_type == "restore"
        assert action.human_approval_required is True


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestDegradationEngine:
    def test_singleton(self):
        e1 = DegradationEngine.get_instance()
        e2 = DegradationEngine.get_instance()
        assert e1 is e2
        DegradationEngine.reset_instance()

    def test_evaluate_empty(self):
        engine = DegradationEngine()
        report = engine.evaluate()
        assert isinstance(report, DegradationReport)
        assert report.overall_result == "pending"
        DegradationEngine.reset_instance()

    def test_evaluate_sse_trigger(self):
        engine = DegradationEngine()
        report = engine.evaluate(triggers=["sse_disconnect"])
        assert report.current_state is not None
        assert len(report.actions) > 0
        DegradationEngine.reset_instance()

    def test_evaluate_emergency(self):
        engine = DegradationEngine()
        report = engine.evaluate(triggers=["critical_failure", "emergency"])
        assert report.overall_result == "emergency"
        DegradationEngine.reset_instance()

    def test_evaluate_multiple_triggers(self):
        engine = DegradationEngine()
        report = engine.evaluate(triggers=["sse_issue", "vendor_fail", "cost_spike"])
        assert len(report.actions) >= 1
        DegradationEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestDegradationReporter:
    def test_export_json(self):
        report = DegradationReport(report_id="DR-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = DegradationReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "DR-TEST-001"

    def test_export_markdown(self):
        report = DegradationReport(
            report_id="DR-TEST-002",
            summary="Degradation evaluation complete.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = DegradationReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "DR-TEST-002" in content
