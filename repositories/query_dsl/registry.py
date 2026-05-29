"""Query Template dataclass and QueryRegistry class.

All queries the LLM may invoke MUST be registered here as pre-approved
parameterized templates. The LLM never generates raw SQL/Cypher -- it
only routes query_name + params through this registry.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pydantic import BaseModel


@dataclass
class QueryTemplate:
    """A single pre-approved query template.

    Attributes:
        name: Unique name the LLM references to invoke this query.
        category: Broad grouping: "defect_analysis", "yield", "trace", "capa".
        required_roles: Roles that are permitted to use this query.
        max_limit: Hard ceiling on the LIMIT/SKIP parameter.
        cache_ttl: Seconds to cache the query result (0 = no cache).
        template: Parameterized SQL or Cypher string (:param for SQL, $param for Cypher).
        parameter_schema: Optional Pydantic model describing expected parameters.
        timeout_ms: Hard timeout for the database call.
        description: Human-readable description shown to the LLM.
    """

    name: str
    category: str  # "defect_analysis", "yield", "trace", "capa"
    required_roles: list[str]
    max_limit: int = 100
    cache_ttl: int = 300
    template: str = ""  # Parameterized SQL or Cypher
    parameter_schema: type[BaseModel] | None = None
    timeout_ms: int = 5000
    description: str = ""


class QueryRegistry:
    """Singleton-style registry for all allowed parameterized queries.

    Separates SQL and Cypher templates into distinct namespaces so the
    correct executor can be selected at run time.
    """

    _sql_queries: dict[str, QueryTemplate] = {}
    _cypher_queries: dict[str, QueryTemplate] = {}

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    @classmethod
    def register_sql(cls, template: QueryTemplate) -> None:
        """Register an SQL query template.

        Raises:
            ValueError: If a template with the same name already exists.
        """
        if template.name in cls._sql_queries:
            raise ValueError(f"SQL query '{template.name}' already registered")
        cls._sql_queries[template.name] = template

    @classmethod
    def register_cypher(cls, template: QueryTemplate) -> None:
        """Register a Cypher query template.

        Raises:
            ValueError: If a template with the same name already exists.
        """
        if template.name in cls._cypher_queries:
            raise ValueError(f"Cypher query '{template.name}' already registered")
        cls._cypher_queries[template.name] = template

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    @classmethod
    def get_sql(cls, name: str) -> QueryTemplate:
        """Retrieve an SQL query template by name.

        Raises:
            ValueError: If the query name is not in the registry.
        """
        if name not in cls._sql_queries:
            raise ValueError(f"SQL query '{name}' not in allowed registry")
        return cls._sql_queries[name]

    @classmethod
    def get_cypher(cls, name: str) -> QueryTemplate:
        """Retrieve a Cypher query template by name.

        Raises:
            ValueError: If the query name is not in the registry.
        """
        if name not in cls._cypher_queries:
            raise ValueError(f"Cypher query '{name}' not in allowed registry")
        return cls._cypher_queries[name]

    # ------------------------------------------------------------------
    # LLM-friendly listing (role-scoped)
    # ------------------------------------------------------------------

    @classmethod
    def list_sql_for_llm(cls, roles: list[str]) -> list[dict]:
        """Return SQL query metadata visible to the given roles.

        Each entry contains name, description, and JSON Schema for
        parameters so the LLM can decide which query to invoke.
        """
        return [
            {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameter_schema.model_json_schema() if t.parameter_schema else {},
            }
            for t in cls._sql_queries.values()
            if any(r in t.required_roles for r in roles)
        ]

    @classmethod
    def list_cypher_for_llm(cls, roles: list[str]) -> list[dict]:
        """Return Cypher query metadata visible to the given roles."""
        return [
            {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameter_schema.model_json_schema() if t.parameter_schema else {},
            }
            for t in cls._cypher_queries.values()
            if any(r in t.required_roles for r in roles)
        ]

    # ------------------------------------------------------------------
    # Lifecycle helpers
    # ------------------------------------------------------------------

    @classmethod
    def clear_sql(cls) -> None:
        """Remove all registered SQL queries."""
        cls._sql_queries.clear()

    @classmethod
    def clear_cypher(cls) -> None:
        """Remove all registered Cypher queries."""
        cls._cypher_queries.clear()

    @classmethod
    def clear_all(cls) -> None:
        """Remove all registered queries (SQL + Cypher)."""
        cls.clear_sql()
        cls.clear_cypher()

    @classmethod
    def count_sql(cls) -> int:
        """Return the number of registered SQL queries."""
        return len(cls._sql_queries)

    @classmethod
    def count_cypher(cls) -> int:
        """Return the number of registered Cypher queries."""
        return len(cls._cypher_queries)
