"""tools/graph_tools/equipment_risk.py — Find defect patterns and risk history linked to specific equipment"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class EquipmentRiskInput(BaseModel):
    equipment_code: str = Field(
        ..., min_length=1, description="Equipment code to analyze risk for"
    )
    limit: int = Field(
        default=20, ge=1, le=100,
        description="Maximum number of defect records to return",
    )


async def equipment_risk_tool_func(
    params: EquipmentRiskInput,
    user_id: str,
    factory_id: str,
    *,
    graph_service=None,
) -> list[dict]:
    """Find defect patterns and risk history linked to specific equipment."""
    if graph_service is not None:
        return await graph_service.find_equipment_risk(
            params.equipment_code, params.limit
        )

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_equipment_risk_tool() -> None:
    ToolRegistry.register(ToolDefinition(
        name="graph.equipment_risk",
        description="Find defect patterns and risk history linked to specific equipment to assess equipment-related quality risks and maintenance needs",
        category="graph",
        purity="readonly",
        func=equipment_risk_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
        ],
        parameter_schema=EquipmentRiskInput,
        timeout_ms=15000,
        cache_enabled=True,
        cache_ttl=300,
        retry_policy=None,
        tags=["risk", "equipment", "graph"],
    ))
