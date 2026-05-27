"""tools/rag_tools/fmea_search.py — Search FMEA (Failure Mode and Effects Analysis) knowledge base"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class FMEASearchInput(BaseModel):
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
    """Search FMEA (Failure Mode and Effects Analysis) knowledge base."""
    if embedding_service is not None and rag_service is not None:
        query_vector = await embedding_service.encode_query(params.query)
        return await rag_service.search_fmea(query_vector, params.top_k)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_fmea_search_tool() -> None:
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
