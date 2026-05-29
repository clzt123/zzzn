"""tests/unit/test_incident_command.py — tests for incident command system"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from operations.incident_command.schemas import (
    IncidentState,
    IncidentTimelineEntry,
    EscalationRule,
    EscalationLevel,
    StakeholderNotification,
    BlastRadiusEstimate,
    MitigationAction,
    MitigationPlan,
    RecoveryVerification,
    IncidentCommandReport,
)
from operations.incident_command.state_machine import IncidentStateMachine
from operations.incident_command.escalation import EscalationAutomation
from operations.incident_command.notification import NotificationRouter
from operations.incident_command.blast_radius import BlastRadiusEstimator
from operations.incident_command.mitigation import MitigationTracker
from operations.incident_command.recovery_verify import RecoveryVerifier
from operations.incident_command.timeline import TimelineStore
from operations.incident_command.engine import IncidentCommandEngine
from operations.incident_command.reporter import IncidentCommandReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestIncidentSchemas:
    def test_incident_state_defaults(self):
        state = IncidentState(incident_id="INC1")
        assert state.state == "detected"
        assert state.severity == "sev3"

    def test_timeline_entry_defaults(self):
        entry = IncidentTimelineEntry(entry_id="E1", incident_id="INC1", event_type="detection")
        assert entry.actor == "system"

    def test_escalation_rule_defaults(self):
        rule = EscalationRule(rule_id="R1", severity="sev2")
        assert rule.initial_level == 1
        assert rule.max_level == 3

    def test_incident_command_report_version(self):
        report = IncidentCommandReport(report_id="ICR-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# State Machine
# ---------------------------------------------------------------------------

class TestIncidentStateMachine:
    def test_create(self):
        sm = IncidentStateMachine()
        state = sm.create("INC1", severity="sev2")
        assert state.incident_id == "INC1"
        assert state.severity == "sev2"

    def test_valid_transition(self):
        sm = IncidentStateMachine()
        state = sm.create("INC1")
        assert sm.can_transition(state, "triaging") is True

    def test_invalid_transition(self):
        sm = IncidentStateMachine()
        state = sm.create("INC1")
        assert sm.can_transition(state, "verified") is False

    def test_terminal(self):
        sm = IncidentStateMachine()
        state = IncidentState(incident_id="INC1", state="closed")
        assert sm.is_terminal(state) is True


# ---------------------------------------------------------------------------
# Escalation
# ---------------------------------------------------------------------------

class TestEscalationAutomation:
    def test_create_rule(self):
        auto = EscalationAutomation()
        rule = auto.create_rule("sev2")
        assert rule.severity == "sev2"

    def test_should_escalate(self):
        auto = EscalationAutomation()
        rule = auto.create_rule("sev2", escalate_every_minutes=10)
        assert auto.should_escalate(rule, current_level=1, elapsed_minutes=15) is True

    def test_should_not_escalate_at_max(self):
        auto = EscalationAutomation()
        rule = auto.create_rule("sev2", max_level=3)
        assert auto.should_escalate(rule, current_level=3, elapsed_minutes=20) is False


# ---------------------------------------------------------------------------
# Notification
# ---------------------------------------------------------------------------

class TestNotificationRouter:
    def test_notify(self):
        router = NotificationRouter()
        notif = router.notify("INC1", "oncall", "Test message")
        assert notif.incident_id == "INC1"
        assert notif.channel == "pagerduty"

    def test_notify_all(self):
        router = NotificationRouter()
        notifications = router.notify_all("INC1", ["oncall", "sre"])
        assert len(notifications) == 2

    def test_channel_for(self):
        router = NotificationRouter()
        assert router.channel_for("sre") == "slack"
        assert router.channel_for("unknown_role") == "email"


# ---------------------------------------------------------------------------
# Blast Radius
# ---------------------------------------------------------------------------

class TestBlastRadiusEstimator:
    def test_estimate(self):
        estimator = BlastRadiusEstimator()
        blast = estimator.estimate("INC1", affected_services=["api", "sse"])
        assert blast.estimated_impact_pct > 0

    def test_severity_from_impact(self):
        estimator = BlastRadiusEstimator()
        assert estimator.severity_from_impact(90.0) == "sev1"
        assert estimator.severity_from_impact(10.0) == "sev5"


# ---------------------------------------------------------------------------
# Mitigation
# ---------------------------------------------------------------------------

class TestMitigationTracker:
    def test_create_plan(self):
        tracker = MitigationTracker()
        plan = tracker.create_plan("INC1")
        assert plan.incident_id == "INC1"

    def test_add_action(self):
        tracker = MitigationTracker()
        plan = tracker.create_plan("INC1")
        action = tracker.add_action(plan, "diagnose", "Investigate")
        assert action.status == "pending"

    def test_progress(self):
        tracker = MitigationTracker()
        plan = tracker.create_plan("INC1")
        tracker.add_action(plan, "diagnose")
        tracker.add_action(plan, "mitigate")
        progress = tracker.progress(plan)
        assert progress["total"] == 2
        assert progress["pending"] == 2


# ---------------------------------------------------------------------------
# Recovery Verify
# ---------------------------------------------------------------------------

class TestRecoveryVerifier:
    def test_verify_all_pass(self):
        verifier = RecoveryVerifier()
        result = verifier.run_standard_checks("INC1")
        assert result.overall_healthy is True
        assert result.checks_failed == 0

    def test_verify_with_failures(self):
        verifier = RecoveryVerifier()
        result = verifier.verify("INC1", [
            {"name": "check1", "passed": True},
            {"name": "check2", "passed": False},
        ])
        assert result.overall_healthy is False


# ---------------------------------------------------------------------------
# Timeline
# ---------------------------------------------------------------------------

class TestTimelineStore:
    def test_add(self):
        store = TimelineStore()
        entry = store.add("INC1", "detection", "Incident detected")
        assert entry.incident_id == "INC1"

    def test_get_entries(self):
        store = TimelineStore()
        store.add("INC1", "detection", "First")
        store.add("INC1", "note", "Second")
        assert store.entry_count("INC1") == 2

    def test_get_last_entry(self):
        store = TimelineStore()
        store.add("INC1", "detection", "First")
        store.add("INC1", "note", "Second")
        last = store.get_last_entry("INC1")
        assert last is not None
        assert last.description == "Second"


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestIncidentCommandEngine:
    def test_singleton(self):
        e1 = IncidentCommandEngine.get_instance()
        e2 = IncidentCommandEngine.get_instance()
        assert e1 is e2
        IncidentCommandEngine.reset_instance()

    def test_process(self):
        engine = IncidentCommandEngine()
        report = engine.process("INC-TEST", severity="sev2", affected_services=["api"])
        assert isinstance(report, IncidentCommandReport)
        assert report.incident is not None
        assert report.mitigation_plan is not None
        assert len(report.mitigation_plan.actions) == 3
        IncidentCommandEngine.reset_instance()

    def test_process_high_impact(self):
        engine = IncidentCommandEngine()
        report = engine.process("INC-HIGH", severity="sev3", affected_services=["a", "b", "c", "d", "e", "f"])
        assert report.incident is not None
        IncidentCommandEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestIncidentCommandReporter:
    def test_export_json(self):
        report = IncidentCommandReport(report_id="ICR-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = IncidentCommandReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "ICR-TEST-001"

    def test_export_markdown(self):
        report = IncidentCommandReport(
            report_id="ICR-TEST-002",
            summary="Incident processed.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = IncidentCommandReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "ICR-TEST-002" in content
