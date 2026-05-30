"""apps/worker/celery_app.py — Celery application configuration"""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

try:
    from celery import Celery

    celery_app = Celery(
        "quality_ai_copilot",
        broker="redis://localhost:6379/0",
        backend="redis://localhost:6379/0",
        include=[
            "apps.worker.tasks.report_tasks",
            "apps.worker.tasks.alert_tasks",
            "apps.worker.tasks.etl_tasks",
            "apps.worker.tasks.brief_tasks",
        ],
    )

    celery_app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="Asia/Shanghai",
        enable_utc=True,
        task_track_started=True,
        task_time_limit=600,
        task_soft_time_limit=540,
        worker_prefetch_multiplier=1,
        worker_max_tasks_per_child=100,
        task_acks_late=True,
        task_reject_on_worker_lost=True,
        task_default_queue="quality_ai_copilot",
        task_routes={
            "apps.worker.tasks.report_tasks.*": {"queue": "quality_ai_copilot"},
            "apps.worker.tasks.alert_tasks.*": {"queue": "quality_ai_copilot"},
            "apps.worker.tasks.etl_tasks.*": {"queue": "quality_ai_copilot"},
            "apps.worker.tasks.brief_tasks.*": {"queue": "quality_ai_copilot"},
        },
        beat_schedule={
            "sync-mes-data-every-5-minutes": {
                "task": "apps.worker.tasks.etl_tasks.sync_mes_data",
                "schedule": 300.0,
                "options": {"queue": "quality_ai_copilot"},
            },
            "generate-daily-brief-every-morning": {
                "task": "apps.worker.tasks.brief_tasks.generate_daily_briefs",
                "schedule": 3600.0,
                "options": {"queue": "quality_ai_copilot"},
            },
            "check-overdue-capas-every-hour": {
                "task": "apps.worker.tasks.alert_tasks.check_overdue_capas",
                "schedule": 3600.0,
                "options": {"queue": "quality_ai_copilot"},
            },
        },
    )

    CELERY_AVAILABLE = True

except ImportError:
    logger.warning("Celery is not installed — worker tasks will not be available")

    class _FakeCelery:
        """Celery 未安装时的虚假 Celery 应用，避免导入时崩溃。

        Attributes:
            tasks: 空任务注册表（dict）。
            conf: 空的 Beat 调度配置命名空间。
        """

        def task(self, *args, **kwargs):
            """装饰器工厂：对装饰的函数不做任何包装，直接返回原函数。

            Args:
                *args: 位置参数（忽略）。
                **kwargs: 关键字参数（忽略）。

            Returns:
                callable: 一个直接返回原函数的装饰器。
            """
            def decorator(func):
                return func
            return decorator

        @property
        def tasks(self):
            """返回空任务注册表。

            Returns:
                dict: 空字典，表示无可用任务。
            """
            return {}

        @property
        def conf(self):
            """返回空的 Beat 调度配置。

            Returns:
                SimpleNamespace: 包含空 beat_schedule 的配置对象。
            """
            from types import SimpleNamespace
            return SimpleNamespace(beat_schedule={})

    celery_app = _FakeCelery()
    CELERY_AVAILABLE = False
