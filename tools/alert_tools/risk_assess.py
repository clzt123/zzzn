"""tools/alert_tools/risk_assess.py — Assess quality risk based on defect count, severity, and production line"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class RiskAssessInput(BaseModel):
    defect_count: int = Field(
        ..., ge=0, description="Number of defects detected"
    )
    severity: str = Field(
        ..., min_length=1, description="Severity level of the defect (e.g., critical, major, minor, cosmetic)"
    )
    line: str = Field(
        ..., min_length=1, description="Production line identifier"
    )


async def risk_assess_tool_func(
    params: RiskAssessInput,
    user_id: str,
    factory_id: str,
    *,
    alert_service=None,
) -> dict:
    """Assess quality risk based on defect count, severity, and production line."""
    if alert_service is not None:
        return await alert_service.assess_risk(
            params.defect_count, params.severity, params.line
        )

    return {"status": "not_implemented", "message": "Service wiring in Phase 7"}


def register_risk_assess_tool() -> None:
    ToolRegistry.register(ToolDefinition(
        name="alert.risk_assess",
        description="Assess quality risk level based on defect count, severity, and production line. Returns risk level (high/medium/low), affected line, defect count, and actionable recommendation",
        category="alert",
        purity="readonly",
        func=risk_assess_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
            UserRole.QUALITY_DIRECTOR,
        ],
        parameter_schema=RiskAssessInput,
        timeout_ms=10000,
        cache_enabled=False,
        cache_ttl=0,
        retry_policy=None,
        tags=["alert", "risk", "assessment"],
    ))
