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
        """Fake Celery app for when Celery is not installed."""
        def task(self, *args, **kwargs):
            def decorator(func):
                return func
            return decorator

        @property
        def tasks(self):
            return {}

        @property
        def conf(self):
            from types import SimpleNamespace
            return SimpleNamespace(beat_schedule={})

    celery_app = _FakeCelery()
    CELERY_AVAILABLE = False
