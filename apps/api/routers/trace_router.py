"""Trace API Router — thin request/response layer"""
from fastapi import APIRouter, Depends
from schemas.trace import BatchTraceRequest, TraceResponse
from apps.api.dependencies import (
    get_current_user,
    require_role,
    get_trace_app_service,
)

router = APIRouter()


@router.post("/batch", response_model=TraceResponse)
async def trace_batch(
    request: BatchTraceRequest,
    user: dict = Depends(require_role("admin", "pqe", "sqe", "quality_supervisor")),
):
    """Trace a material batch through the production knowledge graph.

    Identifies impacted work orders, affected products, and provides
    containment recommendations.

    Requires: admin, pqe, sqe, or quality_supervisor role.
    """
    service = get_trace_app_service()
    return await service.trace(
        request,
        user_id=user["user_id"],
        factory_id=user["factory_id"],
        roles=[user["role"]],
    )


@router.get("/history")
async def get_trace_history(
    user: dict = Depends(get_current_user),
):
    """Get trace history for the current user.

    Placeholder — will query trace_history table in production.
    """
    return {"items": [], "total": 0}
