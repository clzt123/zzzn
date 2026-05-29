"""tools/rag_tools/quality_qa.py — General quality knowledge Q&A search across SOP, FMEA, 8D reports, and quality standards"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class QualityQAInput(BaseModel):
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
    """General quality knowledge Q&A — search across SOP, FMEA, 8D reports, and quality standards."""
    if embedding_service is not None and rag_service is not None:
        query_vector = await embedding_service.encode_query(params.query)
        return await rag_service.search(query_vector, params.doc_types, params.top_k)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_quality_qa_tool() -> None:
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
