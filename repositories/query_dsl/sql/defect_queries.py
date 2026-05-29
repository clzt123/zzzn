"""SQL query templates for defect analysis and CAPA tracking.

All templates include :factory_id for mandatory tenant isolation
injected by the system, never by the LLM.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from repositories.query_dsl.registry import QueryRegistry, QueryTemplate

# ---------------------------------------------------------------------------
# Parameter schemas
# ---------------------------------------------------------------------------


class TopDefectsParams(BaseModel):
    """Parameters for top_defects_by_line."""

    line: str = Field(..., description="Production line identifier")
    days: int = Field(default=7, ge=1, le=90, description="Number of days to look back")
    limit: int = Field(default=10, ge=1, le=100, description="Maximum number of defect codes to return")


class DefectTrendParams(BaseModel):
    """Parameters for defect_trend_by_station."""

    station: str = Field(..., description="Station identifier")
    days: int = Field(default=30, ge=1, le=365, description="Number of days to look back")


class CapaOverdueParams(BaseModel):
    """Parameters for capa_overdue."""

    days_overdue: int = Field(default=0, ge=0, description="Minimum days past due date")


class DefectByEquipmentParams(BaseModel):
    """Parameters for defect_by_equipment."""

    equipment_id: str = Field(..., description="Equipment identifier")
    days: int = Field(default=30, ge=1, le=365, description="Number of days to look back")


class RecentInspectionParams(BaseModel):
    """Parameters for recent_inspection_results."""

    wo_number: str = Field(..., description="Work order number")
    limit: int = Field(default=20, ge=1, le=200, description="Maximum number of records to return")


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_DEFAULT_ROLES = ["PQE", "SQE", "admin", "quality_supervisor", "quality_director"]


def register_defect_queries() -> None:
    """Register all SQL defect-analysis / CAPA query templates."""

    # 1. Top defects by production line
    QueryRegistry.register_sql(
        QueryTemplate(
            name="top_defects_by_line",
            category="defect_analysis",
            required_roles=_DEFAULT_ROLES,
            max_limit=100,
            cache_ttl=300,
            template="""SELECT defect_code, COUNT(*) AS cnt
FROM defects
WHERE factory_id = :factory_id
  AND production_line = :line
  AND created_at >= NOW() - (:days || ' days')::INTERVAL
GROUP BY defect_code
ORDER BY cnt DESC
LIMIT :limit""",
            parameter_schema=TopDefectsParams,
            timeout_ms=5000,
            description="Get top defects by production line within N days",
        )
    )

    # 2. Defect trend by station
    QueryRegistry.register_sql(
        QueryTemplate(
            name="defect_trend_by_station",
            category="defect_analysis",
            required_roles=_DEFAULT_ROLES,
            max_limit=500,
            cache_ttl=300,
            template="""SELECT DATE(created_at) AS defect_date, COUNT(*) AS defect_count
FROM defects
WHERE factory_id = :factory_id
  AND station = :station
  AND created_at >= NOW() - (:days || ' days')::INTERVAL
GROUP BY DATE(created_at)
ORDER BY defect_date ASC""",
            parameter_schema=DefectTrendParams,
            timeout_ms=10000,
            description="Daily defect count trend by station over a date range",
        )
    )

    # 3. Overdue CAPAs
    QueryRegistry.register_sql(
        QueryTemplate(
            name="capa_overdue",
            category="capa",
            required_roles=_DEFAULT_ROLES,
            cache_ttl=120,
            template="""SELECT id, capa_number, title, status, due_date, assigned_to
FROM capa
WHERE factory_id = :factory_id
  AND status NOT IN ('Closed', 'Rejected')
  AND due_date <= NOW() - (:days_overdue || ' days')::INTERVAL
ORDER BY due_date ASC""",
            parameter_schema=CapaOverdueParams,
            timeout_ms=5000,
            description="List overdue CAPAs that are neither closed nor rejected",
        )
    )

    # 4. Defect distribution by equipment
    QueryRegistry.register_sql(
        QueryTemplate(
            name="defect_by_equipment",
            category="defect_analysis",
            required_roles=_DEFAULT_ROLES,
            cache_ttl=300,
            template="""SELECT defect_code, COUNT(*) AS cnt, station
FROM defects
WHERE factory_id = :factory_id
  AND equipment_id = :equipment_id
  AND created_at >= NOW() - (:days || ' days')::INTERVAL
GROUP BY defect_code, station
ORDER BY cnt DESC""",
            parameter_schema=DefectByEquipmentParams,
            timeout_ms=8000,
            description="Defect distribution for a specific piece of equipment",
        )
    )

    # 5. Recent inspection results for a work order
    QueryRegistry.register_sql(
        QueryTemplate(
            name="recent_inspection_results",
            category="defect_analysis",
            required_roles=_DEFAULT_ROLES,
            cache_ttl=60,
            template="""SELECT id, wo_number, station, inspection_result,
       defect_code, inspector, created_at
FROM inspection_results
WHERE factory_id = :factory_id
  AND wo_number = :wo_number
ORDER BY created_at DESC
LIMIT :limit""",
            parameter_schema=RecentInspectionParams,
            timeout_ms=5000,
            description="Most recent inspection records for a given work order",
        )
    )
