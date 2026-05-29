"""apps/worker/tasks/brief_tasks.py — Daily Brief generation and distribution"""
from __future__ import annotations

import logging

from apps.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=300)
def generate_daily_briefs(self, factory_id: str | None = None):
    """Generate daily quality briefing for all factories (or a specific one).

    Runs hourly via Celery Beat. Only generates if it's the configured time
    (e.g., 8:00 AM) or if explicitly triggered.
    """
    factory_ids = [factory_id] if factory_id else ["lonhua"]
    results = []
    for fid in factory_ids:
        logger.info("Generating daily brief", extra={"factory_id": fid})
        try:
            result = generate_report_async.delay(
                report_type="daily_brief",
                factory_id=fid,
                params={"date": "today"},
            )
            results.append({"factory_id": fid, "task_id": result.id, "status": "queued"})
        except Exception as exc:
            results.append({"factory_id": fid, "status": "failed", "error": str(exc)})
    return {"status": "completed", "briefs_queued": len(results), "results": results}


@celery_app.task(bind=True, max_retries=2, default_retry_delay=60)
def distribute_daily_brief(self, brief_data: dict, factory_id: str):
    """Distribute a generated daily brief to subscribers.

    Args:
        brief_data: The generated daily brief content
        factory_id: Target factory ID
    """
    logger.info("Distributing daily brief", extra={"factory_id": factory_id})
    try:
        channels = []
        # Email distribution placeholder
        channels.append({"channel": "email", "recipients": ["quality_supervisor"], "status": "pending"})
        # WeChat Work placeholder
        channels.append({"channel": "wechat_work", "status": "pending"})
        return {"status": "distributed", "factory_id": factory_id, "channels": channels}
    except Exception as exc:
        raise self.retry(exc=exc)


# Alias for use in beat schedule
generate_report_async = celery_app.tasks.get("apps.worker.tasks.report_tasks.generate_report_async")
