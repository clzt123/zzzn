"""apps/worker/tasks/alert_tasks.py — alert dispatch and monitoring tasks"""
from __future__ import annotations

import logging

from apps.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def dispatch_risk_alert(self, alert_data: dict, factory_id: str):
    """Dispatch a risk alert to notification channels.

    Args:
        alert_data: Alert details (alarm_type, severity, line, message, suggested_action)
        factory_id: Target factory ID
    """
    logger.info(
        "Dispatching risk alert",
        extra={
            "alarm_type": alert_data.get("alarm_type"),
            "severity": alert_data.get("severity"),
            "factory_id": factory_id,
        },
    )
    try:
        # TODO: Integrate with notification channels (email, WeChat, Slack, etc.)
        channel_results = _notify_channels(alert_data, factory_id)
        return {
            "status": "dispatched",
            "alert_id": f"ALT-{self.request.id[:8]}",
            "channels": channel_results,
        }
    except Exception as exc:
        logger.error("Alert dispatch failed", exc_info=True)
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=60)
def check_overdue_capas(self, factory_id: str = "lonhua"):
    """Periodic task: check for overdue CAPAs and dispatch alerts."""
    logger.info("Checking overdue CAPAs", extra={"factory_id": factory_id})
    try:
        # Placeholder: wired to CAPAService in Phase 7 integration
        overdue_count = 0
        if overdue_count > 0:
            dispatch_risk_alert.delay(
                alert_data={
                    "alarm_type": "repeat_defect",
                    "severity": "major",
                    "line": "all",
                    "message": f"{overdue_count} overdue CAPAs detected in {factory_id}",
                    "suggested_action": "Review overdue CAPAs and escalate to quality supervisor",
                },
                factory_id=factory_id,
            )
        return {"status": "checked", "overdue_count": overdue_count, "factory_id": factory_id}
    except Exception as exc:
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=1, default_retry_delay=10)
def check_spc_alerts(self, line: str, factory_id: str):
    """Check SPC (Statistical Process Control) for out-of-control signals.

    Args:
        line: Production line to check
        factory_id: Target factory ID
    """
    logger.info("Checking SPC alerts", extra={"line": line, "factory_id": factory_id})
    try:
        # Placeholder: wired to SPC data source in Phase 7
        return {"status": "checked", "line": line, "spc_in_control": True, "factory_id": factory_id}
    except Exception as exc:
        raise self.retry(exc=exc)


def _notify_channels(alert_data: dict, factory_id: str) -> list[dict]:
    """Send alert to configured notification channels.

    Channels are configured per factory. For now, logs the alert.
    Production integration: email, WeChat Work, Slack webhook, SMS.
    """
    channels = []
    severity = alert_data.get("severity", "minor")

    # Log as primary channel for now
    logger.warning(
        f"ALERT [{severity.upper()}] {alert_data.get('alarm_type')} on {alert_data.get('line')}: "
        f"{alert_data.get('message')} — {alert_data.get('suggested_action')}"
    )
    channels.append({"channel": "log", "status": "sent"})

    # Critical alerts: email placeholder
    if severity == "critical":
        channels.append({"channel": "email", "status": "pending", "note": "Email integration in Phase 7"})

    return channels
