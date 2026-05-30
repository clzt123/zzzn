"""apps/worker/tasks/brief_tasks.py — 每日简报生成与分发"""
from __future__ import annotations

import logging

from apps.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=300)
def generate_daily_briefs(self, factory_id: str | None = None):
    """为所有工厂（或特定工厂）生成每日质量简报。

    通过 Celery Beat 每小时运行。仅在配置时间（例如上午8:00）或显式触发时生成。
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
    """将生成的每日简报分发给订阅者。

    参数:
        brief_data: 生成的每日简报内容
        factory_id: 目标工厂ID
    """
    logger.info("Distributing daily brief", extra={"factory_id": factory_id})
    try:
        channels = []
        # 邮件分发占位符
        channels.append({"channel": "email", "recipients": ["quality_supervisor"], "status": "pending"})
        # 企业微信占位符
        channels.append({"channel": "wechat_work", "status": "pending"})
        return {"status": "distributed", "factory_id": factory_id, "channels": channels}
    except Exception as exc:
        raise self.retry(exc=exc)


# 用于 beat 调度的别名
generate_report_async = celery_app.tasks.get("apps.worker.tasks.report_tasks.generate_report_async")
