"""RCA API Router — thin request/response layer"""
from fastapi import APIRouter, Depends
from schemas.rca import RCAAnalyzeRequest, RCAAnalyzeResponse
from apps.api.dependencies import (
    get_current_user,
    require_role,
    get_rca_app_service,
)

router = APIRouter()


@router.post("/analyze", response_model=RCAAnalyzeResponse)
async def analyze_defect(
    request: RCAAnalyzeRequest,
    user: dict = Depends(require_role("admin", "pqe", "sqe", "quality_supervisor")),
):
    """Run root cause analysis on a defect.

    Requires: admin, pqe, sqe, or quality_supervisor role.
    """
    service = get_rca_app_service()
    return await service.analyze(
        request,
        user_id=user["user_id"],
        factory_id=user["factory_id"],
        roles=[user["role"]],
    )


@router.get("/history")
async def get_analysis_history(
    user: dict = Depends(get_current_user),
):
    """Get analysis history for the current user.

    Placeholder — will be backed by analysis_history table in production.
    """
    service = get_rca_app_service()
    return await service.get_history(
        user_id=user["user_id"],
        factory_id=user["factory_id"],
    )
