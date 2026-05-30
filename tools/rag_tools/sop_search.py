"""SOP 搜索工具模块。

搜索标准操作规程（SOP）以获取过程指导、工作指令和质量标准。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class SOPSearchInput(BaseModel):
    """SOP 搜索工具输入参数。

    Attributes:
        query: 自然语言查询，描述所需的过程或指导。
        top_k: 返回的匹配 SOP 文档数量上限（1-20）。
    """
    query: str = Field(
        ..., min_length=5, description="Natural language query describing the procedure or guidance needed"
    )
    top_k: int = Field(
        default=5, ge=1, le=20,
        description="Number of top matching SOP documents to return",
    )


async def sop_search_tool_func(
    params: SOPSearchInput,
    user_id: str,
    factory_id: str,
    *,
    embedding_service=None,
    rag_service=None,
) -> list[dict]:
    """搜索标准操作规程（SOP）以获取过程指导。

    将查询文本编码为向量，在 SOP 知识库中检索最匹配的文档。

    Args:
        params: SOP 搜索输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        embedding_service: 嵌入服务（Phase 7 接线）。
        rag_service: RAG 服务（Phase 7 接线）。

    Returns:
        匹配的 SOP 文档列表，或服务未接入时的占位结果。
    """
    if embedding_service is not None and rag_service is not None:
        query_vector = await embedding_service.encode_query(params.query)
        return await rag_service.search_sop(query_vector, params.top_k)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_sop_search_tool() -> None:
    """向 ToolRegistry 注册 SOP 搜索工具。"""
    ToolRegistry.register(ToolDefinition(
        name="rag.sop_search",
        description="Search Standard Operating Procedures (SOP) for process guidance, work instructions, and quality standards related to the query",
        category="rag",
        purity="readonly",
        func=sop_search_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.NPI_ENGINEER,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
            UserRole.QUALITY_DIRECTOR,
            UserRole.OPERATOR,
        ],
        parameter_schema=SOPSearchInput,
        timeout_ms=20000,
        cache_enabled=True,
        cache_ttl=600,
        retry_policy=None,
        tags=["search", "sop", "rag", "procedures"],
    ))
