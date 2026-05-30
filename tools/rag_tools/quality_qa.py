"""通用质量问答工具模块。

跨 SOP、FMEA、8D 报告和质量标准等知识库进行综合搜索和问答。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class QualityQAInput(BaseModel):
    """通用质量问答工具输入参数。

    Attributes:
        query: 关于质量流程、标准或缺陷的自然语言问题。
        top_k: 返回的匹配文档数量上限（1-20）。
        doc_types: 可选的文档类型过滤（如 ['sop', 'fmea', '8d_report', 'quality_standard']）。
    """
    query: str = Field(
        ..., min_length=5, description="Natural language question about quality processes, standards, or defects"
    )
    top_k: int = Field(
        default=5, ge=1, le=20,
        description="Number of top matching documents to return",
    )
    doc_types: list[str] | None = Field(
        default=None,
        description="Optional filter for document types (e.g., ['sop', 'fmea', '8d_report', 'quality_standard']). If None, searches all types.",
    )


async def quality_qa_tool_func(
    params: QualityQAInput,
    user_id: str,
    factory_id: str,
    *,
    embedding_service=None,
    rag_service=None,
) -> list[dict]:
    """通用质量知识问答——跨 SOP、FMEA、8D 报告和质量标准进行搜索。

    Args:
        params: 质量问答输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        embedding_service: 嵌入服务（Phase 7 接线）。
        rag_service: RAG 服务（Phase 7 接线）。

    Returns:
        匹配的文档列表，或服务未接入时的占位结果。
    """
    if embedding_service is not None and rag_service is not None:
        query_vector = await embedding_service.encode_query(params.query)
        return await rag_service.search(query_vector, params.doc_types, params.top_k)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_quality_qa_tool() -> None:
    """向 ToolRegistry 注册通用质量问答工具。"""
    ToolRegistry.register(ToolDefinition(
        name="rag.quality_qa",
        description="General quality knowledge Q&A — search across SOP, FMEA, 8D reports, and quality standards for answers to quality-related questions",
        category="rag",
        purity="readonly",
        func=quality_qa_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.NPI_ENGINEER,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
            UserRole.QUALITY_DIRECTOR,
            UserRole.OPERATOR,
            UserRole.VIEWER,
        ],
        parameter_schema=QualityQAInput,
        timeout_ms=20000,
        cache_enabled=True,
        cache_ttl=300,
        retry_policy=None,
        tags=["search", "qa", "rag", "knowledge"],
    ))
