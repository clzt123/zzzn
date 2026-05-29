"""operations/incident_command/schemas — typed schemas for incident command"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class IncidentState(BaseModel):
    """Current state of an incident."""

    incident_id: str
    __version__: str = "1.0.0"

    state: Literal["detected", "triaging", "mitigating", "resolving", "resolved", "verified", "closed"] = "detected"
    severity: Literal["sev1", "sev2", "sev3", "sev4", "sev5"] = "sev3"
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class IncidentTimelineEntry(BaseModel):
    """Immutable timeline entry for an incident."""

    entry_id: str
    __version__: str = "1.0.0"

    incident_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    event_type: Literal["detection", "escalation", "mitigation_start", "mitigation_end", "resolution", "verification", "closure", "note"]
    description: str = ""
    actor: str = "system"


class EscalationLevel(BaseModel):
    """Escalation level definition."""

    level_id: str
    __version__: str = "1.0.0"

    level: int = Field(default=1, ge=1, le=5)
    name: str = ""
    notify_roles: list[str] = Field(default_factory=list)
    auto_escalate_after_minutes: int = Field(default=15, ge=1)


class EscalationRule(BaseModel):
    """Rule for automated escalation."""

    rule_id: str
    __version__: str = "1.0.0"

    severity: Literal["sev1", "sev2", "sev3", "sev4", "sev5"]
    initial_level: int = Field(default=1, ge=1)
    max_level: int = Field(default=3, ge=1)
    escalate_every_minutes: int = Field(default=15, ge=1)


class StakeholderNotification(BaseModel):
    """Notification to a stakeholder."""

    notification_id: str
    __version__: str = "1.0.0"

    incident_id: str
    stakeholder_role: str
    channel: Literal["email", "slack", "pagerduty", "webhook", "sms"]
    message: str = ""
    sent_at: datetime | None = None


class BlastRadiusEstimate(BaseModel):
    """Estimated blast radius of an incident."""

    estimate_id: str
    __version__: str = "1.0.0"

    incident_id: str
    affected_services: list[str] = Field(default_factory=list)
    affected_tenants: list[str] = Field(default_factory=list)
    estimated_impact_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    dependency_chain: list[str] = Field(default_factory=list)


class MitigationAction(BaseModel):
    """A single mitigation action."""

    action_id: str
    __version__: str = "1.0.0"

    incident_id: str
    action_type: str
    description: str = ""
    status: Literal["pending", "in_progress", "completed", "failed"] = "pending"
    assigned_to: str = ""


class MitigationPlan(BaseModel):
    """Collection of mitigation actions for an incident."""

    plan_id: str
    __version__: str = "1.0.0"

    incident_id: str
    actions: list[MitigationAction] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class RecoveryVerification(BaseModel):
    """Post-resolution verification result."""

    verification_id: str
    __version__: str = "1.0.0"

    incident_id: str
    checks_passed: int = Field(default=0, ge=0)
    checks_failed: int = Field(default=0, ge=0)
    overall_healthy: bool = False
    verified_at: datetime | None = None


class IncidentCommandReport(BaseModel):
    """Complete incident command report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    incident: IncidentState | None = None
    timeline: list[IncidentTimelineEntry] = Field(default_factory=list)
    escalation: EscalationRule | None = None
    notifications: list[StakeholderNotification] = Field(default_factory=list)
    blast_radius: BlastRadiusEstimate | None = None
    mitigation_plan: MitigationPlan | None = None
    recovery_verification: RecoveryVerification | None = None
    summary: str = ""
    overall_result: Literal["pending", "active", "mitigated", "resolved", "verified"] = "pending"
