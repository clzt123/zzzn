"""tools/graph_tools/batch_trace.py — Trace material batch impact through BOM and production graph"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class BatchTraceInput(BaseModel):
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
    """Trace material batch impact through BOM and production graph."""
    if graph_service is not None:
        return await graph_service.trace_batch(params.batch_number)

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_batch_trace_tool() -> None:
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
