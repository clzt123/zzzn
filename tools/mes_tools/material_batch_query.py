"""物料批次查询工具模块。

通过 MES 系统查询物料批次信息，包括供应商、批号、数量、收货日期和检验状态。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition, RetryPolicy
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class MaterialBatchQueryInput(BaseModel):
    """物料批次查询工具输入参数。

    Attributes:
        batch_number: 要查询的物料批次号。
    """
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
    """通过 MES 系统查询物料批次信息。

    Args:
        params: 物料批次查询输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        mes_service: MES 服务（Phase 7 接线）。

    Returns:
        物料批次详情字典，或服务未接入时的占位结果。
    """
    if mes_service is not None:
        return await mes_service.get_material_batch(params.batch_number)

    return {"status": "not_implemented", "message": "Service wiring in Phase 7"}


def register_material_batch_query_tool() -> None:
    """向 ToolRegistry 注册物料批次查询工具。"""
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
