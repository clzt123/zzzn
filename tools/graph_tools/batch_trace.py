"""批次追溯工具模块。

通过 BOM 和生产图追踪物料批次的影响范围，识别受影响的工单、产品和下游流程。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class BatchTraceInput(BaseModel):
    """批次追溯工具输入参数。

    Attributes:
        batch_number: 要追溯的物料批次号。
        max_depth: 在生产图中遍历的最大深度（1-5）。
    """
    batch_number: str = Field(
        ..., min_length=1, description="Material batch number to trace"
    )
    max_depth: int = Field(
        default=3, ge=1, le=5,
        description="Maximum depth to traverse in the production graph",
    )


async def batch_trace_tool_func(
    params: BatchTraceInput,
    user_id: str,
    factory_id: str,
    *,
    graph_service=None,
) -> list[dict]:
    """通过 BOM 和生产图追踪物料批次的影响范围。

    Args:
        params: 批次追溯输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        graph_service: 图服务（Phase 7 接线）。

    Returns:
        图节点列表，或服务未接入时的占位结果。
    """
    if graph_service is not None:
        return await graph_service.trace_batch(params.batch_number)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_batch_trace_tool() -> None:
    """向 ToolRegistry 注册批次追溯工具。"""
    ToolRegistry.register(ToolDefinition(
        name="graph.batch_trace",
        description="Trace material batch impact through BOM and production graph to identify affected work orders, products, and downstream processes",
        category="graph",
        purity="readonly",
        func=batch_trace_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
        ],
        parameter_schema=BatchTraceInput,
        timeout_ms=15000,
        cache_enabled=True,
        cache_ttl=300,
        retry_policy=None,
        tags=["trace", "graph", "batch"],
    ))
