"""operations/incident_command/escalation — rule-based escalation"""

from __future__ import annotations

import uuid

from operations.incident_command.schemas import EscalationRule, EscalationLevel


class EscalationAutomation:
    """Manages rule-based incident escalation."""

    def create_rule(
        self,
        severity: str,
        initial_level: int = 1,
        max_level: int = 3,
        escalate_every_minutes: int = 15,
    ) -> EscalationRule:
        return EscalationRule(
            rule_id=f"esc-rule-{uuid.uuid4().hex[:8]}",
            severity=severity,
            initial_level=initial_level,
            max_level=max_level,
            escalate_every_minutes=escalate_every_minutes,
        )

    def create_level(
        self,
        level: int,
        name: str = "",
        notify_roles: list[str] | None = None,
        auto_escalate_after_minutes: int = 15,
    ) -> EscalationLevel:
        return EscalationLevel(
            level_id=f"esc-level-{uuid.uuid4().hex[:8]}",
            level=level,
            name=name or f"Level {level}",
            notify_roles=notify_roles or [],
            auto_escalate_after_minutes=auto_escalate_after_minutes,
        )

    def should_escalate(
        self,
        rule: EscalationRule,
        current_level: int,
        elapsed_minutes: int,
    ) -> bool:
        if current_level >= rule.max_level:
            return False
        return elapsed_minutes >= rule.escalate_every_minutes

    def next_level(self, rule: EscalationRule, current_level: int) -> int:
        return min(current_level + 1, rule.max_level)
