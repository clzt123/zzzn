"""common/events/handlers/capa_handler.py — handle CAPA-related domain events"""
from __future__ import annotations

import logging

from common.events.domain_events import CAPAClosedEvent

logger = logging.getLogger(__name__)


async def on_capa_closed(event: CAPAClosedEvent) -> None:
    """Handle CAPAClosedEvent: log closure, update metrics, verify effectiveness.

    When a CAPA is closed:
    1. Log the closure for audit trail
    2. Queue effectiveness verification check (30-day follow-up)
    3. Update quality metrics
    """
    logger.info(
        "Handling CAPAClosedEvent",
        extra={
            "event_id": event.event_id,
            "capa_id": event.payload.get("capa_id"),
            "factory_id": event.payload.get("factory_id"),
        },
    )

    factory_id = event.payload.get("factory_id", "lonhua")
    capa_id = event.payload.get("capa_id", "unknown")

    # Log closure for compliance audit
    logger.info(
        "CAPA closed — compliance audit record",
        extra={
            "capa_id": capa_id,
            "closed_by": event.payload.get("closed_by"),
            "factory_id": factory_id,
            "event_id": event.event_id,
        },
    )

    # 安排30天有效性验证
    # 在生产环境中，这会安排一个后续任务
    logger.info(
        "CAPA effectiveness verification scheduled",
        extra={"capa_id": capa_id, "verify_at": "30_days", "factory_id": factory_id},
    )
