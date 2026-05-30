"""相似缺陷查找工具模块。

通过缺陷类型和工位在图数据库中查找相似的历史缺陷记录，
辅助根因分析和模式识别。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class SimilarDefectsInput(BaseModel):
    """相似缺陷查找工具输入参数。

    Attributes:
        defect_type: 要搜索的缺陷类型（如 bridging、open_circuit）。
        station: 发现缺陷的生产工位。
        limit: 返回的相似缺陷结果数量上限（1-50）。
    """
    defect_type: str = Field(
        ..., min_length=1, description="Type of defect to search for (e.g., bridging, open_circuit)"
    )
    station: str = Field(
        ..., min_length=1, description="Production station where the defect was found"
    )
    limit: int = Field(
        default=10, ge=1, le=50,
        description="Maximum number of similar defect results to return",
    )


async def similar_defects_tool_func(
    params: SimilarDefectsInput,
    user_id: str,
    factory_id: str,
    *,
    graph_service=None,
) -> list[dict]:
    """通过缺陷类型和工位查找相似的历史缺陷。

    Args:
        params: 相似缺陷查找输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        graph_service: 图服务（Phase 7 接线）。

    Returns:
        相似缺陷记录列表，或服务未接入时的占位结果。
    """
    if graph_service is not None:
        return await graph_service.find_similar_defects(
            params.defect_type, params.station, params.limit
        )

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_similar_defects_tool() -> None:
    """向 ToolRegistry 注册相似缺陷查找工具。"""
    ToolRegistry.register(ToolDefinition(
        name="graph.similar_defects",
        description="Find similar historical defects by defect type and station to aid in root cause analysis and pattern recognition",
        category="graph",
        purity="readonly",
        func=similar_defects_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
        ],
        parameter_schema=SimilarDefectsInput,
        timeout_ms=15000,
        cache_enabled=True,
        cache_ttl=300,
        retry_policy=None,
        tags=["similarity", "defects", "graph"],
    ))
