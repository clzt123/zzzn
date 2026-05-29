"""common/events/handlers/report_handler.py — handle report-related domain events"""
from __future__ import annotations

import logging

from common.events.domain_events import ReportGeneratedEvent, RiskAlertTriggeredEvent

logger = logging.getLogger(__name__)


async def on_report_generated(event: ReportGeneratedEvent) -> None:
    """Handle ReportGeneratedEvent: distribute report, log generation.

    When a report is generated:
    1. Log the generation for audit
    2. Queue distribution (email, WeChat, etc.) if auto-distribute is enabled
    """
    logger.info(
        "Handling ReportGeneratedEvent",
        extra={
            "event_id": event.event_id,
            "report_type": event.payload.get("report_type"),
            "report_id": event.payload.get("report_id"),
            "factory_id": event.payload.get("factory_id"),
        },
    )

    report_type = event.payload.get("report_type")
    factory_id = event.payload.get("factory_id")

    # Auto-distribute daily briefs
    if report_type == "daily_brief":
        try:
            from apps.worker.tasks.brief_tasks import distribute_daily_brief

            distribute_daily_brief.delay(
                brief_data=event.payload,
                factory_id=factory_id,
            )
        except Exception:
            logger.warning("Failed to queue brief distribution (Celery may not be running)")


async def on_risk_alert_triggered(event: RiskAlertTriggeredEvent) -> None:
    """Handle RiskAlertTriggeredEvent: dispatch to notification channels.

    When a risk alert is triggered:
    1. Log the alert
    2. Dispatch via notification channels based on severity
    """
    logger.info(
        "Handling RiskAlertTriggeredEvent",
        extra={
            "event_id": event.event_id,
            "risk_level": event.payload.get("risk_level"),
            "production_line": event.payload.get("production_line"),
            "factory_id": event.payload.get("factory_id"),
        },
    )

    risk_level = event.payload.get("risk_level", "low")
    factory_id = event.payload.get("factory_id", "lonhua")

    if risk_level in ("high", "critical"):
        try:
            from apps.worker.tasks.alert_tasks import dispatch_risk_alert

            dispatch_risk_alert.delay(
                alert_data={
                    "alarm_type": "spc_alert",
                    "severity": risk_level,
                    "line": event.payload.get("production_line", "unknown"),
                    "message": f"High risk detected on {event.payload.get('production_line')}: {event.payload.get('message', '')}",
                    "suggested_action": event.payload.get("recommended_action", "Investigate and contain"),
                },
                factory_id=factory_id,
            )
        except Exception:
            logger.warning("Failed to dispatch risk alert (Celery may not be running)")
