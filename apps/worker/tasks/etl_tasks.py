"""apps/worker/tasks/etl_tasks.py — MES data sync and ETL tasks"""
from __future__ import annotations

import logging

from apps.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=120)
def sync_mes_data(self, factory_id: str = "lonhua"):
    """Periodic task: sync MES data (work orders, batches, inspections) for a factory.

    Runs every 5 minutes via Celery Beat.
    In production, pulls from MES API via the configured adapter.
    """
    logger.info("Starting MES data sync", extra={"factory_id": factory_id, "task_id": self.request.id})
    try:
        results = {
            "work_orders_synced": 0,
            "batches_synced": 0,
            "inspections_synced": 0,
            "factory_id": factory_id,
            "status": "completed",
        }
        # TODO Phase 7: Wire MESAdapterService.get_work_order() etc.
        logger.info("MES data sync completed", extra=results)
        return results
    except Exception as exc:
        logger.error("MES data sync failed", exc_info=True)
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=60)
def sync_work_order(self, wo_number: str, factory_id: str):
    """Sync a single work order from MES.

    Args:
        wo_number: Work order number
        factory_id: Target factory ID
    """
    logger.info("Syncing work order", extra={"wo_number": wo_number, "factory_id": factory_id})
    try:
        return {"wo_number": wo_number, "status": "synced", "factory_id": factory_id}
    except Exception as exc:
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=60)
def sync_material_batch(self, batch_number: str, factory_id: str):
    """Sync a single material batch from MES/ERP.

    Args:
        batch_number: Material batch number
        factory_id: Target factory ID
    """
    logger.info("Syncing material batch", extra={"batch_number": batch_number, "factory_id": factory_id})
    try:
        return {"batch_number": batch_number, "status": "synced", "factory_id": factory_id}
    except Exception as exc:
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def sync_defect_records(self, factory_id: str, days: int = 1):
    """Sync defect records from MES inspection data.

    Args:
        factory_id: Target factory ID
        days: Number of days to sync (default: last 1 day)
    """
    logger.info("Syncing defect records", extra={"factory_id": factory_id, "days": days})
    try:
        return {"defects_synced": 0, "factory_id": factory_id, "days": days, "status": "completed"}
    except Exception as exc:
        raise self.retry(exc=exc)
