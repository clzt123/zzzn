"""FMEA 搜索工具模块。

搜索 FMEA（失效模式与影响分析）知识库，获取已知失效模式及其原因和控制方法。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class FMEASearchInput(BaseModel):
    """FMEA 搜索工具输入参数。

    Attributes:
        query: 自然语言查询，描述要搜索的失效模式或影响。
        top_k: 返回的匹配 FMEA 条目数量上限（1-20）。
    """
    query: str = Field(
        ..., min_length=5, description="Natural language query describing the failure mode or effect to search for"
    )
    top_k: int = Field(
        default=5, ge=1, le=20,
        description="Number of top matching FMEA entries to return",
    )


async def fmea_search_tool_func(
    params: FMEASearchInput,
    user_id: str,
    factory_id: str,
    *,
    embedding_service=None,
    rag_service=None,
) -> list[dict]:
    """搜索 FMEA（失效模式与影响分析）知识库。

    将查询编码为向量，检索已知失效模式、影响、原因和推荐控制措施。

    Args:
        params: FMEA 搜索输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        embedding_service: 嵌入服务（Phase 7 接线）。
        rag_service: RAG 服务（Phase 7 接线）。

    Returns:
        匹配的 FMEA 条目列表，或服务未接入时的占位结果。
    """
    if embedding_service is not None and rag_service is not None:
        query_vector = await embedding_service.encode_query(params.query)
        return await rag_service.search_fmea(query_vector, params.top_k)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_fmea_search_tool() -> None:
    """向 ToolRegistry 注册 FMEA 搜索工具。"""
    ToolRegistry.register(ToolDefinition(
        name="rag.fmea_search",
        description="Search FMEA (Failure Mode and Effects Analysis) knowledge base for known failure modes, their effects, causes, and recommended controls",
        category="rag",
        purity="readonly",
        func=fmea_search_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.NPI_ENGINEER,
            UserRole.ADMIN,
        ],
        parameter_schema=FMEASearchInput,
        timeout_ms=20000,
        cache_enabled=True,
        cache_ttl=600,
        retry_policy=None,
        tags=["search", "fmea", "rag", "failure_mode"],
    ))
