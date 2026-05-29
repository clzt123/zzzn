"""Cypher query templates for batch trace and defect pattern analysis.

Every matched node includes ``n.factory_id = $factory_id`` to enforce
tenant isolation at the graph level.  The ``$factory_id`` parameter is
injected by the system, never supplied by the LLM.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from repositories.query_dsl.registry import QueryRegistry, QueryTemplate

# ---------------------------------------------------------------------------
# Parameter schemas
# ---------------------------------------------------------------------------


class BatchTraceParams(BaseModel):
    """Parameters for batch_trace."""

    batch_number: str = Field(..., description="Batch number to trace through the BOM graph")
    max_depth: int = Field(default=3, ge=1, le=5, description="Maximum depth to traverse the BOM graph")


class SimilarDefectsParams(BaseModel):
    """Parameters for similar_defects."""

    defect_type: str = Field(..., description="Defect type code to search for")
    station: str = Field(..., description="Station identifier")
    limit: int = Field(default=10, ge=1, le=50, description="Maximum number of similar defects to return")


class EquipmentDefectChainParams(BaseModel):
    """Parameters for equipment_defect_chain."""

    equipment_id: str = Field(..., description="Equipment identifier")
    days: int = Field(default=30, ge=1, le=365, description="Number of days to look back")


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_DEFAULT_ROLES = ["PQE", "SQE", "admin", "quality_supervisor", "quality_director"]


def register_cypher_queries() -> None:
    """Register all Cypher graph-query templates."""

    # 1. Trace batch impact through the BOM graph
    QueryRegistry.register_cypher(
        QueryTemplate(
            name="batch_trace",
            category="trace",
            required_roles=["PQE", "SQE", "admin", "quality_supervisor"],
            cache_ttl=120,
            template="""MATCH (b:Batch {batch_number: $batch_number})
WHERE b.factory_id = $factory_id
WITH b
MATCH path = (b)-[:CONTAINS|PRODUCED_BY*1..$max_depth]-(related)
WHERE related.factory_id = $factory_id
RETURN path
LIMIT 100""",
            parameter_schema=BatchTraceParams,
            timeout_ms=15000,
            description="Trace a batch's impact through the BOM graph up to a configurable depth",
        )
    )

    # 2. Find similar historical defects by type and station
    QueryRegistry.register_cypher(
        QueryTemplate(
            name="similar_defects",
            category="defect_analysis",
            required_roles=_DEFAULT_ROLES,
            cache_ttl=600,
            template="""MATCH (d:Defect)
WHERE d.factory_id = $factory_id
  AND d.defect_type = $defect_type
  AND d.station = $station
RETURN d.defect_code, d.description, d.created_at, d.wo_number
ORDER BY d.created_at DESC
LIMIT $limit""",
            parameter_schema=SimilarDefectsParams,
            timeout_ms=10000,
            description="Find similar defects by type and station from historical records",
        )
    )

    # 3. Find defect patterns linked to specific equipment
    QueryRegistry.register_cypher(
        QueryTemplate(
            name="equipment_defect_chain",
            category="defect_analysis",
            required_roles=_DEFAULT_ROLES,
            cache_ttl=300,
            template="""MATCH (e:Equipment {equipment_id: $equipment_id})
WHERE e.factory_id = $factory_id
WITH e
MATCH (e)-[:PRODUCED_BY|INSPECTED_ON*1..5]-(d:Defect)
WHERE d.factory_id = $factory_id
  AND d.created_at >= datetime() - duration({days: $days})
RETURN e.equipment_id, d.defect_code, d.station, d.created_at
ORDER BY d.created_at DESC
LIMIT 200""",
            parameter_schema=EquipmentDefectChainParams,
            timeout_ms=15000,
            description="Identify defect patterns associated with a specific piece of equipment",
        )
    )
