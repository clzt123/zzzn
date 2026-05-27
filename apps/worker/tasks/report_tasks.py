"""apps/worker/tasks/report_tasks.py — async report generation tasks"""
from __future__ import annotations

import logging

from apps.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_report_async(self, report_type: str, factory_id: str, params: dict):
    """Generate a quality report asynchronously.

    Args:
        report_type: One of "8d", "scar", "mrb", "daily_brief"
        factory_id: Target factory ID for tenant isolation
        params: Report-specific parameters (defect_code, production_line, batch_number, etc.)
    """
    logger.info(
        "Starting report generation",
        extra={"report_type": report_type, "factory_id": factory_id, "task_id": self.request.id},
    )
    try:
        # Phase 7 wiring: instantiate orchestrator, generate report
        # For now, return placeholder result
        result = {
            "status": "completed",
            "report_type": report_type,
            "factory_id": factory_id,
            "report_id": f"RPT-{self.request.id[:8]}",
            "message": "Report generation will be wired in Phase 7 integration",
        }
        logger.info("Report generation completed", extra={"report_id": result["report_id"]})
        return result
    except Exception as exc:
        logger.error("Report generation failed", exc_info=True)
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def export_report_pdf(self, report_id: str, factory_id: str):
    """Export a generated report to PDF format.

    Args:
        report_id: ID of the report to export
        factory_id: Target factory ID
    """
    logger.info("Exporting report to PDF", extra={"report_id": report_id, "factory_id": factory_id})
    try:
        return {
            "status": "completed",
            "report_id": report_id,
            "format": "pdf",
            "download_url": f"/api/v1/report/{report_id}/download",
        }
    except Exception as exc:
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def batch_generate_reports(self, report_requests: list[dict], factory_id: str):
    """Generate multiple reports in batch.

    Args:
        report_requests: List of {report_type, params} dicts
        factory_id: Target factory ID
    """
    results = []
    for req in report_requests:
        try:
            result = generate_report_async.delay(
                report_type=req["report_type"],
                factory_id=factory_id,
                params=req.get("params", {}),
            )
            results.append({"report_type": req["report_type"], "task_id": result.id, "status": "queued"})
        except Exception as exc:
            results.append({"report_type": req["report_type"], "status": "failed", "error": str(exc)})
    return {"status": "batch_queued", "count": len(results), "results": results}
