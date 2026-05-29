"""Report API Router — thin request/response layer"""
from fastapi import APIRouter, Depends
from schemas.report import ReportGenerateRequest, ReportResponse
from apps.api.dependencies import (
    get_current_user,
    require_role,
    get_report_app_service,
)

router = APIRouter()


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportGenerateRequest,
    user: dict = Depends(require_role("admin", "pqe", "quality_supervisor", "quality_director")),
):
    """Generate a quality report (8D, SCAR, MRB, or daily brief).

    Requires: admin, pqe, quality_supervisor, or quality_director role.
    """
    service = get_report_app_service()
    return await service.generate(
        request,
        user_id=user["user_id"],
        factory_id=user["factory_id"],
        roles=[user["role"]],
    )


@router.get("/history")
async def get_report_history(
    user: dict = Depends(get_current_user),
):
    """Get report history for the current user.

    Placeholder — will query report_history table in production.
    """
    return {"items": [], "total": 0}
