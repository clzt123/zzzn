"""tools/sql_tools/query_executor.py â?Execute pre-approved SQL query by name via QueryRegistry"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole
from repositories.query_dsl.registry import QueryRegistry


class QueryExecutorInput(BaseModel):
    query_name: str = Field(
        ..., min_length=1,
        description="Name of the pre-approved SQL query to execute. Available queries: top_defects_by_line, defect_trend_by_station, capa_overdue, defect_by_equipment, recent_inspection_results, yield_trend, line_yield_comparison",
    )
    params: dict = Field(
        default_factory=dict,
        description="Parameters to pass to the query template. Must match the query's parameter schema.",
    )


async def query_executor_tool_func(
    params: QueryExecutorInput,
    user_id: str,
    factory_id: str,
    *,
    query_registry=None,
) -> dict:
    """Execute a pre-approved SQL query by name.

    This tool does NOT execute raw SQL from LLM input. Instead, it:
    1. Looks up the query_name in QueryRegistry
    2. Validates params against the query's parameter_schema (if defined)
    3. Returns the validated query_name, template, and params for execution via Repository in Phase 7
    """
    qr = query_registry if query_registry is not None else QueryRegistry

    # Attempt to retrieve the query template â?will raise if not found
    template = qr.get_sql(params.query_name)

    # Validate params against the parameter_schema if one is defined
    validated_params = params.params

    if template.parameter_schema is not None:
        validated = template.parameter_schema(**params.params)
        validated_params = validated.model_dump()

    return {
        "query_name": template.name,
        "template": template.template,
        "params": validated_params,
        "status": "validated",
    }


def register_query_executor_tool() -> None:
    ToolRegistry.register(ToolDefinition(
        name="sql.query_executor",
        description="Execute pre-approved SQL query by name. Available queries: top_defects_by_line, defect_trend_by_station, capa_overdue, defect_by_equipment, recent_inspection_results, yield_trend, line_yield_comparison",
        category="sql",
        purity="readonly",
        func=query_executor_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
            UserRole.QUALITY_DIRECTOR,
        ],
        parameter_schema=QueryExecutorInput,
        timeout_ms=5000,
        cache_enabled=False,
        cache_ttl=0,
        retry_policy=None,
        tags=["sql", "query", "readonly"],
    ))
