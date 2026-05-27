"""Pre-approved SQL query templates for the Query DSL Registry."""

from query_dsl.sql.defect_queries import register_defect_queries
from query_dsl.sql.yield_queries import register_yield_queries

__all__ = ["register_defect_queries", "register_yield_queries"]
