"""tools/mes_tools/material_batch_query.py — Query MES for material batch information"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition, RetryPolicy
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class MaterialBatchQueryInput(BaseModel):
    batch_number: str = Field(
        ..., min_length=3, description="Material batch number to query"
    )


async def material_batch_query_tool_func(
    params: MaterialBatchQueryInput,
    user_id: str,
    factory_id: str,
    *,
    mes_service=None,
) -> dict:
    """Query MES for material batch information."""
    if mes_service is not None:
        return await mes_service.get_material_batch(params.batch_number)

    return {"status": "not_implemented", "message": "Service wiring in Phase 7"}


def register_material_batch_query_tool() -> None:
    ToolRegistry.register(ToolDefinition(
        name="mes.material_batch_query",
        description="Query the Manufacturing Execution System (MES) for material batch details including supplier, lot number, quantity, receipt date, and inspection status",
        category="mes",
        purity="external",
        func=material_batch_query_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
        ],
        parameter_schema=MaterialBatchQueryInput,
        timeout_ms=15000,
        cache_enabled=False,
        cache_ttl=0,
        retry_policy=RetryPolicy(max_retries=3, backoff_factor=2.0, max_delay_seconds=30.0),
        tags=["mes", "material", "batch", "external"],
    ))
