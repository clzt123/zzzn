"""工单查询工具模块。

通过 MES 系统查询工单详情，包括产品、数量、状态、工艺路线和计划日期。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition, RetryPolicy
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class WorkOrderQueryInput(BaseModel):
    """工单查询工具输入参数。

    Attributes:
        wo_number: 要查询的工单号。
    """
    wo_number: str = Field(
        ..., min_length=3, description="Work order number to query"
    )


async def work_order_query_tool_func(
    params: WorkOrderQueryInput,
    user_id: str,
    factory_id: str,
    *,
    mes_service=None,
) -> dict:
    """通过 MES 系统查询工单详情。

    Args:
        params: 工单查询输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        mes_service: MES 服务（Phase 7 接线）。

    Returns:
        工单详情字典，或服务未接入时的占位结果。
    """
    if mes_service is not None:
        return await mes_service.get_work_order(params.wo_number)

    return {"status": "not_implemented", "message": "Service wiring in Phase 7"}


def register_work_order_query_tool() -> None:
    """向 ToolRegistry 注册工单查询工具。"""
    ToolRegistry.register(ToolDefinition(
        name="mes.work_order_query",
        description="Query the Manufacturing Execution System (MES) for work order details including product, quantity, status, routing, and scheduled dates",
        category="mes",
        purity="external",
        func=work_order_query_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.NPI_ENGINEER,
            UserRole.ADMIN,
        ],
        parameter_schema=WorkOrderQueryInput,
        timeout_ms=15000,
        cache_enabled=False,
        cache_ttl=0,
        retry_policy=RetryPolicy(max_retries=3, backoff_factor=2.0, max_delay_seconds=30.0),
        tags=["mes", "work_order", "external"],
    ))
