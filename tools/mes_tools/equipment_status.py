"""tools/mes_tools/equipment_status.py — Query MES for equipment status"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition, RetryPolicy
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class EquipmentStatusInput(BaseModel):
    equipment_code: str = Field(
        ..., min_length=2, description="Equipment code to query status for"
    )


async def equipment_status_tool_func(
    params: EquipmentStatusInput,
    user_id: str,
    factory_id: str,
    *,
    mes_service=None,
) -> dict:
    """Query MES for equipment status."""
    if mes_service is not None:
        return await mes_service.get_equipment_status(params.equipment_code)

    return {"status": "not_implemented", "message": "Service wiring in Phase 7"}


def register_equipment_status_tool() -> None:
    ToolRegistry.register(ToolDefinition(
        name="mes.equipment_status",
        description="Query the Manufacturing Execution System (MES) for current equipment status including availability, maintenance state, current job, and performance metrics",
        category="mes",
        purity="external",
        func=equipment_status_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
        ],
        parameter_schema=EquipmentStatusInput,
        timeout_ms=10000,
        cache_enabled=False,
        cache_ttl=0,
        retry_policy=RetryPolicy(max_retries=2, backoff_factor=1.5, max_delay_seconds=15.0),
        tags=["mes", "equipment", "status", "external"],
    ))
