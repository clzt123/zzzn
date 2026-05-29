"""Query DSL Registry - Pre-approved parameterized query templates.

ADR-004: LLM can NEVER generate raw SQL/Cypher. Instead, this registry
defines ALL allowed parameterized queries. The LLM only routes
query_name + params, and the system fills in parameters safely.
"""

from repositories.query_dsl.registry import QueryRegistry, QueryTemplate

__all__ = ["QueryRegistry", "QueryTemplate"]
