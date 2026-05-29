"""tools/rag_tools/sop_search.py — Search Standard Operating Procedures for process guidance"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class SOPSearchInput(BaseModel):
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
    """Search Standard Operating Procedures for process guidance."""
    if embedding_service is not None and rag_service is not None:
        query_vector = await embedding_service.encode_query(params.query)
        return await rag_service.search_sop(query_vector, params.top_k)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_sop_search_tool() -> None:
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
