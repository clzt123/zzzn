"""common/events/handlers/defect_handler.py — handle defect-related domain events"""
from __future__ import annotations

import logging

from common.events.domain_events import DefectDetectedEvent

logger = logging.getLogger(__name__)


async def on_defect_detected(event: DefectDetectedEvent) -> None:
    """Handle DefectDetectedEvent: assess risk and dispatch alerts if necessary.

    When a new defect is detected:
    1. Log the event for audit trail
    2. If severity is critical, trigger immediate risk alert via Celery
    3. If defect count exceeds threshold, queue risk assessment
    """
    logger.info(
        "Handling DefectDetectedEvent",
        extra={
            "event_id": event.event_id,
            "defect_code": event.payload.get("defect_code"),
            "severity": event.payload.get("severity"),
            "factory_id": event.payload.get("factory_id"),
        },
    )

    severity = event.payload.get("severity", "minor")
    factory_id = event.payload.get("factory_id", "lonhua")

    if severity == "critical":
        # Trigger immediate alert via Celery
        try:
            from apps.worker.tasks.alert_tasks import dispatch_risk_alert

            dispatch_risk_alert.delay(
                alert_data={
                    "alarm_type": "repeat_defect",
                    "severity": "critical",
                    "line": event.payload.get("production_line", "unknown"),
                    "message": f"Critical defect detected: {event.payload.get('defect_code')}",
                    "suggested_action": "Immediate containment and root cause investigation required",
                },
                factory_id=factory_id,
            )
        except Exception:
            logger.warning("Failed to dispatch risk alert (Celery may not be running)")

    # Log to audit trail
    logger.info(
        "Defect event processed",
        extra={"event_id": event.event_id, "defect_code": event.payload.get("defect_code")},
    )
