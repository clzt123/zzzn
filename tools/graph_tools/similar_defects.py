"""tools/graph_tools/similar_defects.py — Find similar historical defects by defect type and station"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class SimilarDefectsInput(BaseModel):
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
    """Find similar historical defects by defect type and station."""
    if graph_service is not None:
        return await graph_service.find_similar_defects(
            params.defect_type, params.station, params.limit
        )

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_similar_defects_tool() -> None:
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
