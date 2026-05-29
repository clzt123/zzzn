"""operations/incident_command/engine — singleton incident command engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Literal

from operations.incident_command.schemas import (
    IncidentCommandReport,
    IncidentState,
)
from operations.incident_command.state_machine import IncidentStateMachine
from operations.incident_command.escalation import EscalationAutomation
from operations.incident_command.notification import NotificationRouter
from operations.incident_command.blast_radius import BlastRadiusEstimator
from operations.incident_command.mitigation import MitigationTracker
from operations.incident_command.recovery_verify import RecoveryVerifier
from operations.incident_command.timeline import TimelineStore


class IncidentCommandEngine:
    """Singleton engine orchestrating all incident command capabilities."""

    _instance: IncidentCommandEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.state_machine = IncidentStateMachine()
        self.escalation = EscalationAutomation()
        self.notification = NotificationRouter()
        self.blast_radius = BlastRadiusEstimator()
        self.mitigation = MitigationTracker()
        self.recovery = RecoveryVerifier()
        self.timeline = TimelineStore()

    @classmethod
    def get_instance(cls) -> IncidentCommandEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def process(
        self,
        incident_id: str,
        severity: str = "sev3",
        affected_services: list[str] | None = None,
        affected_tenants: list[str] | None = None,
    ) -> IncidentCommandReport:
        # Create incident state
        incident = self.state_machine.create(incident_id, severity)
        self.timeline.add(incident_id, "detection", f"Incident {incident_id} detected with severity {severity}")

        # Transition to triaging
        if self.state_machine.can_transition(incident, "triaging"):
            self.state_machine.transition(incident, "triaging")
            self.timeline.add(incident_id, "escalation", "Incident moved to triaging")

        # Estimate blast radius
        blast = self.blast_radius.estimate(
            incident_id,
            affected_services=affected_services,
            affected_tenants=affected_tenants,
        )

        # Auto-escalate severity based on impact
        impact_severity = self.blast_radius.severity_from_impact(blast.estimated_impact_pct)
        if impact_severity < incident.severity:  # lower = more severe
            incident.severity = impact_severity

        # Create escalation rule
        esc_rule = self.escalation.create_rule(incident.severity)

        # Create mitigation plan
        plan = self.mitigation.create_plan(incident_id)
        self.mitigation.add_action(plan, "diagnose", "Investigate root cause", "oncall")
        self.mitigation.add_action(plan, "mitigate", "Apply immediate mitigation", "oncall")
        self.mitigation.add_action(plan, "verify", "Verify system health", "sre")

        # Transition to mitigating
        if self.state_machine.can_transition(incident, "mitigating"):
            self.state_machine.transition(incident, "mitigating")
            self.timeline.add(incident_id, "mitigation_start", "Mitigation actions initiated")

        # Mark first action as in progress
        if plan.actions:
            self.mitigation.update_status(plan.actions[0], "in_progress")

        # Send notifications
        notifications = self.notification.notify_all(
            incident_id,
            ["oncall", "sre"],
            f"Incident {incident_id} ({incident.severity}) — blast radius impact: {blast.estimated_impact_pct:.1f}%",
        )

        # Recovery verification
        verification = self.recovery.run_standard_checks(incident_id)

        report_id = f"IC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # Overall result
        if verification.overall_healthy:
            overall: Literal["pending", "active", "mitigated", "resolved", "verified"] = "resolved"
        elif plan.actions and any(a.status == "in_progress" for a in plan.actions):
            overall = "active"
        else:
            overall = "pending"

        return IncidentCommandReport(
            report_id=report_id,
            incident=incident,
            timeline=self.timeline.get_entries(incident_id),
            escalation=esc_rule,
            notifications=notifications,
            blast_radius=blast,
            mitigation_plan=plan,
            recovery_verification=verification,
            summary=f"Incident {incident_id}: {incident.severity}, blast radius {blast.estimated_impact_pct:.1f}%, {len(plan.actions)} mitigation actions",
            overall_result=overall,
        )
