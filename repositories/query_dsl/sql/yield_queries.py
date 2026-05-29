"""SQL query templates for yield analysis.

All templates include :factory_id for mandatory tenant isolation
injected by the system, never by the LLM.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from repositories.query_dsl.registry import QueryRegistry, QueryTemplate

# ---------------------------------------------------------------------------
# Parameter schemas
# ---------------------------------------------------------------------------


class YieldTrendParams(BaseModel):
    """Parameters for yield_trend."""

    line: str = Field(..., description="Production line identifier")
    days: int = Field(default=30, ge=1, le=365, description="Number of days to look back")


class LineYieldComparisonParams(BaseModel):
    """Parameters for line_yield_comparison."""

    lines: list[str] = Field(..., min_length=1, max_length=20, description="List of production line identifiers")
    days: int = Field(default=7, ge=1, le=90, description="Number of days to look back")


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_DEFAULT_ROLES = ["PQE", "SQE", "admin", "quality_supervisor", "quality_director"]


def register_yield_queries() -> None:
    """Register all SQL yield-analysis query templates."""

    # 1. Daily yield trend for a line
    QueryRegistry.register_sql(
        QueryTemplate(
            name="yield_trend",
            category="yield",
            required_roles=_DEFAULT_ROLES,
            max_limit=366,
            cache_ttl=300,
            template="""SELECT DATE(created_at) AS record_date,
       SUM(CASE WHEN result = 'PASS' THEN 1 ELSE 0 END) AS pass_count,
       COUNT(*) AS total_count,
       ROUND(
           100.0 * SUM(CASE WHEN result = 'PASS' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
           2
       ) AS yield_pct
FROM inspection_results
WHERE factory_id = :factory_id
  AND production_line = :line
  AND created_at >= NOW() - (:days || ' days')::INTERVAL
GROUP BY DATE(created_at)
ORDER BY record_date ASC""",
            parameter_schema=YieldTrendParams,
            timeout_ms=10000,
            description="Daily yield trend (pass percentage) for a production line",
        )
    )

    # 2. Yield comparison across multiple lines
    QueryRegistry.register_sql(
        QueryTemplate(
            name="line_yield_comparison",
            category="yield",
            required_roles=_DEFAULT_ROLES,
            max_limit=100,
            cache_ttl=300,
            template="""SELECT production_line,
       SUM(CASE WHEN result = 'PASS' THEN 1 ELSE 0 END) AS pass_count,
       COUNT(*) AS total_count,
       ROUND(
           100.0 * SUM(CASE WHEN result = 'PASS' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
           2
       ) AS yield_pct
FROM inspection_results
WHERE factory_id = :factory_id
  AND production_line = ANY(:lines)
  AND created_at >= NOW() - (:days || ' days')::INTERVAL
GROUP BY production_line
ORDER BY yield_pct DESC""",
            parameter_schema=LineYieldComparisonParams,
            timeout_ms=10000,
            description="Compare yield percentage across multiple production lines",
        )
    )
