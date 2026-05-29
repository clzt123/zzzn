"""apps/worker/scheduler.py — Celery Beat scheduler entry point and manual trigger helpers"""
from __future__ import annotations

from apps.worker.celery_app import celery_app


def run_beat():
    """Start Celery Beat scheduler."""
    celery_app.start(["beat", "--loglevel=info"])


def run_worker(concurrency: int = 4):
    """Start Celery worker."""
    celery_app.start([
        "worker",
        "--loglevel=info",
        f"--concurrency={concurrency}",
        "--pool=prefork",
    ])


def trigger_manual(task_name: str, **kwargs):
    """Manually trigger a Celery task by name."""
    task = celery_app.tasks.get(task_name)
    if task is None:
        raise ValueError(f"Task '{task_name}' not found in Celery app")
    return task.delay(**kwargs)
