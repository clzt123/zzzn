"""operations/incident_command/notification — stakeholder routing"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.incident_command.schemas import StakeholderNotification


class NotificationRouter:
    """Routes notifications to stakeholders based on incident context."""

    _ROLE_CHANNELS: dict[str, str] = {
        "oncall": "pagerduty",
        "sre": "slack",
        "engineering_lead": "email",
        "product_manager": "slack",
        "executive": "email",
    }

    def notify(
        self,
        incident_id: str,
        stakeholder_role: str,
        message: str = "",
    ) -> StakeholderNotification:
        channel = self._ROLE_CHANNELS.get(stakeholder_role, "email")
        return StakeholderNotification(
            notification_id=f"notif-{uuid.uuid4().hex[:8]}",
            incident_id=incident_id,
            stakeholder_role=stakeholder_role,
            channel=channel,
            message=message,
            sent_at=datetime.utcnow(),
        )

    def notify_all(
        self,
        incident_id: str,
        roles: list[str],
        message: str = "",
    ) -> list[StakeholderNotification]:
        return [self.notify(incident_id, role, message) for role in roles]

    def channel_for(self, role: str) -> str:
        return self._ROLE_CHANNELS.get(role, "email")
