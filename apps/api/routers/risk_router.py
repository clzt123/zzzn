"""Risk API Router — thin request/response layer"""
from fastapi import APIRouter, Depends, Query
from schemas.risk import RiskDashboardResponse
from apps.api.dependencies import (
    get_current_user,
    require_role,
    get_risk_app_service,
)

router = APIRouter()


@router.get("/assess", response_model=RiskDashboardResponse)
async def assess_risk(
    production_line: str = Query(..., description="Production line identifier"),
    time_window_days: int = Query(30, ge=1, le=365),
    user: dict = Depends(require_role("admin", "pqe", "quality_supervisor", "quality_director")),
):
    """Assess production quality risk for a specific production line.

    Requires: admin, pqe, quality_supervisor, or quality_director role.
    """
    service = get_risk_app_service()
    return await service.assess(
        production_line=production_line,
        time_window_days=time_window_days,
        user_id=user["user_id"],
        factory_id=user["factory_id"],
        roles=[user["role"]],
    )


@router.get("/alerts")
async def get_alerts(
    user: dict = Depends(get_current_user),
):
    """Get active risk alerts.

    Placeholder — will query alert repository in production.
    """
    return {"active_alerts": [], "total": 0}
