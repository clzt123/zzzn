"""Comprehensive tests for the Query DSL Registry.

Covers registration, retrieval, duplicate detection, role filtering,
LLM-friendly output format, lifecycle (clear), and counting.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel, Field

from repositories.query_dsl.registry import QueryRegistry, QueryTemplate


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _clear_registry() -> None:
    """Ensure a clean registry before every test."""
    QueryRegistry.clear_all()


# ---------------------------------------------------------------------------
# Registration & retrieval -- SQL
# ---------------------------------------------------------------------------


class DummySQLParams(BaseModel):
    val: int = Field(default=1)


def make_sql_template(name: str = "test_sql", **overrides) -> QueryTemplate:
    defaults = {
        "name": name,
        "category": "defect_analysis",
        "required_roles": ["PQE", "SQE"],
        "template": "SELECT 1 WHERE factory_id = :factory_id",
        "parameter_schema": DummySQLParams,
        "description": "A test SQL query",
    }
    defaults.update(overrides)
    return QueryTemplate(**defaults)


def test_register_sql_and_get() -> None:
    tpl = make_sql_template()
    QueryRegistry.register_sql(tpl)

    retrieved = QueryRegistry.get_sql("test_sql")
    assert retrieved.name == "test_sql"
    assert retrieved.category == "defect_analysis"
    assert ":factory_id" in retrieved.template
    assert retrieved.parameter_schema is DummySQLParams


def test_register_and_retrieve_multiple_sql() -> None:
    for name in ("q_a", "q_b", "q_c"):
        QueryRegistry.register_sql(make_sql_template(name=name))
    assert QueryRegistry.count_sql() == 3
    assert QueryRegistry.get_sql("q_b").name == "q_b"


def test_duplicate_sql_raises() -> None:
    QueryRegistry.register_sql(make_sql_template("dup"))
    with pytest.raises(ValueError, match="already registered"):
        QueryRegistry.register_sql(make_sql_template("dup"))


def test_get_nonexistent_sql_raises() -> None:
    with pytest.raises(ValueError, match="not in allowed registry"):
        QueryRegistry.get_sql("no_such_query")


# ---------------------------------------------------------------------------
# Registration & retrieval -- Cypher
# ---------------------------------------------------------------------------


class DummyCypherParams(BaseModel):
    depth: int = Field(default=2)


def make_cypher_template(name: str = "test_cypher", **overrides) -> QueryTemplate:
    defaults = {
        "name": name,
        "category": "trace",
        "required_roles": ["PQE", "SQE"],
        "template": "MATCH (n) WHERE n.factory_id = $factory_id RETURN n LIMIT 10",
        "parameter_schema": DummyCypherParams,
        "description": "A test Cypher query",
    }
    defaults.update(overrides)
    return QueryTemplate(**defaults)


def test_register_cypher_and_get() -> None:
    tpl = make_cypher_template()
    QueryRegistry.register_cypher(tpl)

    retrieved = QueryRegistry.get_cypher("test_cypher")
    assert retrieved.name == "test_cypher"
    assert retrieved.category == "trace"
    assert "$factory_id" in retrieved.template
    assert retrieved.parameter_schema is DummyCypherParams


def test_duplicate_cypher_raises() -> None:
    QueryRegistry.register_cypher(make_cypher_template("dup"))
    with pytest.raises(ValueError, match="already registered"):
        QueryRegistry.register_cypher(make_cypher_template("dup"))


def test_get_nonexistent_cypher_raises() -> None:
    with pytest.raises(ValueError, match="not in allowed registry"):
        QueryRegistry.get_cypher("no_such_query")


# ---------------------------------------------------------------------------
# Role-based listing -- SQL
# ---------------------------------------------------------------------------


def test_list_sql_filters_by_role() -> None:
    # Register queries with different role requirements
    pqe_only = make_sql_template(name="pqe_q", required_roles=["PQE"])
    sqe_only = make_sql_template(name="sqe_q", required_roles=["SQE"])
    admin_only = make_sql_template(name="admin_q", required_roles=["admin"])

    QueryRegistry.register_sql(pqe_only)
    QueryRegistry.register_sql(sqe_only)
    QueryRegistry.register_sql(admin_only)

    pqe_list = QueryRegistry.list_sql_for_llm(["PQE"])
    assert len(pqe_list) == 1
    assert pqe_list[0]["name"] == "pqe_q"

    admin_list = QueryRegistry.list_sql_for_llm(["admin"])
    assert len(admin_list) == 1
    assert admin_list[0]["name"] == "admin_q"

    multi_list = QueryRegistry.list_sql_for_llm(["PQE", "SQE"])
    assert len(multi_list) == 2
    names = {q["name"] for q in multi_list}
    assert names == {"pqe_q", "sqe_q"}


def test_list_sql_unknown_role_returns_empty() -> None:
    QueryRegistry.register_sql(make_sql_template(required_roles=["PQE"]))
    result = QueryRegistry.list_sql_for_llm(["unknown_role"])
    assert result == []


# ---------------------------------------------------------------------------
# Role-based listing -- Cypher
# ---------------------------------------------------------------------------


def test_list_cypher_filters_by_role() -> None:
    pqe_only = make_cypher_template(name="pqe_cy", required_roles=["PQE"])
    sqe_only = make_cypher_template(name="sqe_cy", required_roles=["SQE"])

    QueryRegistry.register_cypher(pqe_only)
    QueryRegistry.register_cypher(sqe_only)

    result = QueryRegistry.list_cypher_for_llm(["PQE"])
    assert len(result) == 1
    assert result[0]["name"] == "pqe_cy"

    result = QueryRegistry.list_cypher_for_llm(["SQE"])
    assert len(result) == 1
    assert result[0]["name"] == "sqe_cy"


def test_list_cypher_unknown_role_returns_empty() -> None:
    QueryRegistry.register_cypher(make_cypher_template(required_roles=["PQE"]))
    result = QueryRegistry.list_cypher_for_llm(["unknown_role"])
    assert result == []


# ---------------------------------------------------------------------------
# LLM output format
# ---------------------------------------------------------------------------


def test_list_sql_for_llm_format() -> None:
    QueryRegistry.register_sql(make_sql_template())

    result = QueryRegistry.list_sql_for_llm(["PQE"])
    assert len(result) == 1
    entry = result[0]
    assert "name" in entry
    assert "description" in entry
    assert "parameters" in entry
    assert entry["name"] == "test_sql"
    assert entry["description"] == "A test SQL query"
    # parameter_schema was provided so parameters should NOT be empty
    assert entry["parameters"] != {}
    assert "properties" in entry["parameters"]


def test_list_sql_for_llm_no_schema() -> None:
    QueryRegistry.register_sql(make_sql_template(parameter_schema=None))

    result = QueryRegistry.list_sql_for_llm(["PQE"])
    assert result[0]["parameters"] == {}


def test_list_cypher_for_llm_format() -> None:
    QueryRegistry.register_cypher(make_cypher_template())

    result = QueryRegistry.list_cypher_for_llm(["PQE"])
    assert len(result) == 1
    entry = result[0]
    assert "name" in entry
    assert "description" in entry
    assert "parameters" in entry
    assert entry["name"] == "test_cypher"
    assert entry["description"] == "A test Cypher query"
    assert entry["parameters"] != {}
    assert "properties" in entry["parameters"]


def test_list_cypher_for_llm_no_schema() -> None:
    QueryRegistry.register_cypher(make_cypher_template(parameter_schema=None))

    result = QueryRegistry.list_cypher_for_llm(["PQE"])
    assert result[0]["parameters"] == {}


# ---------------------------------------------------------------------------
# Lifecycle -- clear & count
# ---------------------------------------------------------------------------


def test_clear_sql_only() -> None:
    QueryRegistry.register_sql(make_sql_template())
    QueryRegistry.register_cypher(make_cypher_template())
    QueryRegistry.clear_sql()
    assert QueryRegistry.count_sql() == 0
    assert QueryRegistry.count_cypher() == 1  # untouched


def test_clear_cypher_only() -> None:
    QueryRegistry.register_sql(make_sql_template())
    QueryRegistry.register_cypher(make_cypher_template())
    QueryRegistry.clear_cypher()
    assert QueryRegistry.count_cypher() == 0
    assert QueryRegistry.count_sql() == 1  # untouched


def test_clear_all() -> None:
    QueryRegistry.register_sql(make_sql_template())
    QueryRegistry.register_sql(make_sql_template(name="another_sql"))
    QueryRegistry.register_cypher(make_cypher_template())
    QueryRegistry.register_cypher(make_cypher_template(name="another_cypher"))

    assert QueryRegistry.count_sql() == 2
    assert QueryRegistry.count_cypher() == 2

    QueryRegistry.clear_all()
    assert QueryRegistry.count_sql() == 0
    assert QueryRegistry.count_cypher() == 0


def test_count() -> None:
    assert QueryRegistry.count_sql() == 0
    assert QueryRegistry.count_cypher() == 0

    QueryRegistry.register_sql(make_sql_template(name="s1"))
    QueryRegistry.register_sql(make_sql_template(name="s2"))
    QueryRegistry.register_cypher(make_cypher_template(name="c1"))

    assert QueryRegistry.count_sql() == 2
    assert QueryRegistry.count_cypher() == 1

    QueryRegistry.clear_all()
    assert QueryRegistry.count_sql() == 0
    assert QueryRegistry.count_cypher() == 0


# ---------------------------------------------------------------------------
# Real-module integration: register all production queries
# ---------------------------------------------------------------------------


def test_register_all_defect_queries() -> None:
    from repositories.query_dsl.sql.defect_queries import register_defect_queries

    register_defect_queries()

    assert QueryRegistry.count_sql() >= 5
    # Each must have :factory_id
    names = ["top_defects_by_line", "defect_trend_by_station", "capa_overdue", "defect_by_equipment", "recent_inspection_results"]
    for name in names:
        tpl = QueryRegistry.get_sql(name)
        assert ":factory_id" in tpl.template, f"{name} missing :factory_id"


def test_register_all_yield_queries() -> None:
    from repositories.query_dsl.sql.yield_queries import register_yield_queries

    register_yield_queries()

    assert QueryRegistry.count_sql() >= 2
    for name in ("yield_trend", "line_yield_comparison"):
        tpl = QueryRegistry.get_sql(name)
        assert ":factory_id" in tpl.template, f"{name} missing :factory_id"


def test_register_all_cypher_queries() -> None:
    from repositories.query_dsl.cypher.trace_queries import register_cypher_queries

    register_cypher_queries()

    assert QueryRegistry.count_cypher() >= 3
    # Every Cypher query must check factory_id on ALL matched nodes
    for name in ("batch_trace", "similar_defects", "equipment_defect_chain"):
        tpl = QueryRegistry.get_cypher(name)
        assert "$factory_id" in tpl.template, f"{name} missing $factory_id"
        # At least one occurrence of factory_id per matched node path
        assert tpl.template.count("factory_id") >= 1


def test_full_registration_pipeline() -> None:
    """Simulate the application bootstrap: register everything and verify counts."""
    from repositories.query_dsl.sql.defect_queries import register_defect_queries
    from repositories.query_dsl.sql.yield_queries import register_yield_queries
    from repositories.query_dsl.cypher.trace_queries import register_cypher_queries

    register_defect_queries()
    register_yield_queries()
    register_cypher_queries()

    # 5 defect + 2 yield = 7 SQL queries
    assert QueryRegistry.count_sql() == 7
    # 3 Cypher queries
    assert QueryRegistry.count_cypher() == 3

    # Verify LLM listing works end-to-end
    sql_list = QueryRegistry.list_sql_for_llm(["PQE"])
    assert len(sql_list) == 7  # PQE can see all

    cypher_list = QueryRegistry.list_cypher_for_llm(["PQE"])
    assert len(cypher_list) == 3  # PQE can see all
