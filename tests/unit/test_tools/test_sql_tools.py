"""tests/unit/test_tools/test_sql_tools.py â?Tests for SQL query executor tool"""

import pytest
from pydantic import BaseModel, Field

from common.exceptions import PermissionException
from domain.quality.enums import UserRole
from tools.registry import ToolRegistry, ToolExecutionContext
from repositories.query_dsl.registry import QueryRegistry, QueryTemplate

from tools.sql_tools.query_executor import (
    QueryExecutorInput,
    query_executor_tool_func,
    register_query_executor_tool,
)


@pytest.fixture(autouse=True)
def _clear_registry():
    """Ensure a clean registry and QueryRegistry before every test."""
    ToolRegistry.clear()
    QueryRegistry.clear_all()
    yield
    ToolRegistry.clear()
    QueryRegistry.clear_all()


# ---------------------------------------------------------------------------
# Helper: register sample queries for testing
# ---------------------------------------------------------------------------

class SampleQueryParams(BaseModel):
    days: int = Field(default=7, ge=1, le=90)


class SampleQueryParams2(BaseModel):
    line: str = Field(..., min_length=1)


@pytest.fixture
def registered_queries():
    """Register sample query templates in QueryRegistry for testing."""
    QueryRegistry.register_sql(QueryTemplate(
        name="top_defects_by_line",
        category="defect_analysis",
        required_roles=["pqe", "admin"],
        template="SELECT * FROM defects WHERE line = :line LIMIT :limit",
        parameter_schema=SampleQueryParams2,
        description="Get top defects by production line",
    ))
    QueryRegistry.register_sql(QueryTemplate(
        name="yield_trend",
        category="yield",
        required_roles=["pqe", "quality_supervisor"],
        template="SELECT date, yield_pct FROM yield_history WHERE days <= :days",
        parameter_schema=SampleQueryParams,
        description="Get yield trend data",
    ))
    QueryRegistry.register_sql(QueryTemplate(
        name="simple_query_no_schema",
        category="yield",
        required_roles=["pqe"],
        template="SELECT 1",
        parameter_schema=None,  # No parameter schema
        description="A simple query with no params schema",
    ))


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestQueryExecutorTool:
    def test_register_successful(self):
        register_query_executor_tool()
        tool = ToolRegistry.get("sql.query_executor")
        assert tool.name == "sql.query_executor"
        assert tool.category == "sql"
        assert tool.purity == "readonly"
        assert tool.cache_enabled is False
        assert UserRole.PQE in tool.required_roles
        assert UserRole.QUALITY_DIRECTOR in tool.required_roles
        assert tool.parameter_schema is QueryExecutorInput
        assert "sql" in tool.tags

    def test_input_schema_valid(self):
        params = QueryExecutorInput(query_name="top_defects_by_line", params={"line": "SMT-L1"})
        assert params.query_name == "top_defects_by_line"
        assert params.params == {"line": "SMT-L1"}

    def test_input_schema_empty_params_default(self):
        params = QueryExecutorInput(query_name="some_query")
        assert params.params == {}

    @pytest.mark.asyncio
    async def test_execute_valid_query_with_params(self, registered_queries):
        register_query_executor_tool()
        params = QueryExecutorInput(
            query_name="top_defects_by_line",
            params={"line": "SMT-L1"},
        )
        result = await query_executor_tool_func(
            params, user_id="u1", factory_id="lonhua",
        )
        assert result["query_name"] == "top_defects_by_line"
        assert result["status"] == "validated"
        assert ":line" in result["template"]
        assert result["params"]["line"] == "SMT-L1"

    @pytest.mark.asyncio
    async def test_execute_valid_query_params_validated(self, registered_queries):
        register_query_executor_tool()
        params = QueryExecutorInput(
            query_name="yield_trend",
            params={"days": 30},
        )
        result = await query_executor_tool_func(
            params, user_id="u1", factory_id="lonhua",
        )
        assert result["query_name"] == "yield_trend"
        assert result["status"] == "validated"
        assert result["params"]["days"] == 30

    @pytest.mark.asyncio
    async def test_execute_query_without_param_schema(self, registered_queries):
        register_query_executor_tool()
        params = QueryExecutorInput(
            query_name="simple_query_no_schema",
            params={"extra": "should_not_be_validated"},
        )
        result = await query_executor_tool_func(
            params, user_id="u1", factory_id="lonhua",
        )
        assert result["query_name"] == "simple_query_no_schema"
        assert result["status"] == "validated"
        assert result["params"] == {"extra": "should_not_be_validated"}

    @pytest.mark.asyncio
    async def test_execute_invalid_query_name_raises(self, registered_queries):
        register_query_executor_tool()
        params = QueryExecutorInput(
            query_name="nonexistent_query",
            params={},
        )
        with pytest.raises(ValueError) as exc_info:
            await query_executor_tool_func(
                params, user_id="u1", factory_id="lonhua",
            )
        assert "not in allowed registry" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_execute_with_custom_registry(self):
        """Test that query_registry injection works correctly."""
        register_query_executor_tool()
        # Setup a known query in the shared registry (cleared by fixture)
        QueryRegistry.clear_all()
        QueryRegistry.register_sql(QueryTemplate(
            name="custom_query",
            category="defect_analysis",
            required_roles=["pqe"],
            template="SELECT custom_col FROM custom_table",
            parameter_schema=None,
            description="A custom test query",
        ))

        params = QueryExecutorInput(query_name="custom_query")
        result = await query_executor_tool_func(
            params, user_id="u1", factory_id="lonhua",
        )
        assert result["query_name"] == "custom_query"
        assert result["status"] == "validated"

    @pytest.mark.asyncio
    async def test_execute_permission_denied(self, registered_queries):
        register_query_executor_tool()
        context = ToolExecutionContext(
            user_id="viewer1",
            factory_id="lonhua",
            user_roles=[UserRole.VIEWER],
        )
        with pytest.raises(PermissionException) as exc_info:
            await ToolRegistry.execute(
                "sql.query_executor",
                {"query_name": "top_defects_by_line", "params": {"line": "L1"}},
                context,
            )
        assert exc_info.value.code == "TOOL_DENIED"

    @pytest.mark.asyncio
    async def test_execute_invalid_params_schema(self, registered_queries):
        """Test that params that don't match parameter_schema raise validation error."""
        register_query_executor_tool()
        # top_defects_by_line requires "line" as a string, but we pass invalid data
        params = QueryExecutorInput(
            query_name="top_defects_by_line",
            params={},  # missing required "line" field
        )
        with pytest.raises(Exception):
            await query_executor_tool_func(
                params, user_id="u1", factory_id="lonhua",
            )


class TestQueryExecutorRoleFiltering:
    """Verify that the list_for_llm properly filters roles for sql tools."""

    def test_list_for_llm_excludes_viewer(self, registered_queries):
        register_query_executor_tool()
        tools = ToolRegistry.list_for_llm([UserRole.VIEWER])
        assert len(tools) == 0

    def test_list_for_llm_includes_pqe(self, registered_queries):
        register_query_executor_tool()
        tools = ToolRegistry.list_for_llm([UserRole.PQE])
        assert len(tools) == 1
        assert tools[0]["name"] == "sql.query_executor"

    def test_list_for_llm_includes_admin(self, registered_queries):
        register_query_executor_tool()
        tools = ToolRegistry.list_for_llm([UserRole.ADMIN])
        assert len(tools) == 1
        assert tools[0]["name"] == "sql.query_executor"
