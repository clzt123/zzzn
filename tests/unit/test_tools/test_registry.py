"""tests/unit/test_tools/test_registry.py — comprehensive tests for ToolRegistry"""

import pytest
from pydantic import BaseModel

from common.exceptions import AgentException, PermissionException
from domain.quality.enums import UserRole
from tools.base import ToolDefinition, RetryPolicy
from tools.registry import ToolRegistry, ToolExecutionContext


# ---------------------------------------------------------------------------
# Shared test helpers
# ---------------------------------------------------------------------------

class DummyParams(BaseModel):
    query: str


async def dummy_tool_func(params: DummyParams, user_id: str, factory_id: str) -> dict:
    return {"result": params.query, "factory": factory_id}


async def mutating_tool_func(params: DummyParams, user_id: str, factory_id: str) -> dict:
    return {"status": "updated", "query": params.query}


async def admin_only_func(params: DummyParams, user_id: str, factory_id: str) -> dict:
    return {"admin": True, "query": params.query}


# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _clear_registry():
    """Ensure a clean registry before every test."""
    ToolRegistry.clear()
    yield
    ToolRegistry.clear()


# ---------------------------------------------------------------------------
# Test helpers
# ---------------------------------------------------------------------------

def make_dummy_tool(name: str = "dummy_tool") -> ToolDefinition:
    return ToolDefinition(
        name=name,
        description="A dummy tool for testing",
        category="graph",
        purity="readonly",
        func=dummy_tool_func,
        required_roles=[UserRole.PQE],
        parameter_schema=DummyParams,
    )


def make_mutating_tool(name: str = "mutating_tool") -> ToolDefinition:
    return ToolDefinition(
        name=name,
        description="A mutating tool for testing",
        category="sql",
        purity="mutating",
        func=mutating_tool_func,
        required_roles=[UserRole.ADMIN],
        parameter_schema=DummyParams,
        idempotency_key_path="query",
    )


def make_pqe_context() -> ToolExecutionContext:
    return ToolExecutionContext(
        user_id="u1",
        factory_id="lonhua",
        user_roles=[UserRole.PQE],
    )


# ===================================================================
# Test 1: register and get
# ===================================================================

class TestRegisterAndGet:
    def test_register_and_get(self):
        tool = make_dummy_tool()
        ToolRegistry.register(tool)

        retrieved = ToolRegistry.get("dummy_tool")

        assert retrieved is tool
        assert retrieved.name == "dummy_tool"
        assert retrieved.purity == "readonly"
        assert retrieved.category == "graph"
        assert retrieved.required_roles == [UserRole.PQE]
        assert retrieved.parameter_schema is DummyParams

    def test_register_retry_policy_defaults(self):
        tool = ToolDefinition(
            name="retry_tool",
            description="Tool with retry policy",
            category="graph",
            purity="readonly",
            func=dummy_tool_func,
            required_roles=[UserRole.PQE],
            parameter_schema=DummyParams,
            retry_policy=RetryPolicy(),
        )
        ToolRegistry.register(tool)
        retrieved = ToolRegistry.get("retry_tool")
        assert retrieved.retry_policy is not None
        assert retrieved.retry_policy.max_retries == 3
        assert retrieved.retry_policy.backoff_factor == 2.0
        assert retrieved.retry_policy.max_delay_seconds == 30.0

    def test_register_with_tags(self):
        tool = ToolDefinition(
            name="tagged_tool",
            description="Tool with tags",
            category="rag",
            purity="readonly",
            func=dummy_tool_func,
            required_roles=[UserRole.VIEWER],
            parameter_schema=DummyParams,
            tags=["search", "knowledge"],
        )
        ToolRegistry.register(tool)
        retrieved = ToolRegistry.get("tagged_tool")
        assert retrieved.tags == ["search", "knowledge"]


# ===================================================================
# Test 2: duplicate registration raises AgentException
# ===================================================================

class TestDuplicateRegistration:
    def test_duplicate_registration_raises(self):
        ToolRegistry.register(make_dummy_tool())
        with pytest.raises(AgentException) as exc_info:
            ToolRegistry.register(make_dummy_tool())
        assert exc_info.value.code == "TOOL_DUP"
        assert "dummy_tool" in exc_info.value.message


# ===================================================================
# Test 3: get nonexistent raises AgentException
# ===================================================================

class TestGetNonexistent:
    def test_get_nonexistent_raises(self):
        with pytest.raises(AgentException) as exc_info:
            ToolRegistry.get("nonexistent")
        assert exc_info.value.code == "TOOL_NOT_FOUND"
        assert "nonexistent" in exc_info.value.message


# ===================================================================
# Test 4: list filters by role
# ===================================================================

class TestListFiltersByRole:
    def test_list_filters_by_role(self):
        ToolRegistry.register(make_dummy_tool("pqe_tool"))
        ToolRegistry.register(make_mutating_tool("admin_tool"))

        # PQE role should only see pqe_tool
        pqe_tools = ToolRegistry.list_for_llm([UserRole.PQE])
        assert len(pqe_tools) == 1
        assert pqe_tools[0]["name"] == "pqe_tool"

        # ADMIN role should see admin_tool but not pqe_tool
        admin_tools = ToolRegistry.list_for_llm([UserRole.ADMIN])
        assert len(admin_tools) == 1
        assert admin_tools[0]["name"] == "admin_tool"

    def test_list_multiple_roles_sees_all_allowed(self):
        ToolRegistry.register(make_dummy_tool("pqe_tool"))
        ToolRegistry.register(make_mutating_tool("admin_tool"))

        tools = ToolRegistry.list_for_llm([UserRole.PQE, UserRole.ADMIN])
        assert len(tools) == 2
        names = {t["name"] for t in tools}
        assert names == {"pqe_tool", "admin_tool"}

    def test_list_returns_function_calling_format(self):
        ToolRegistry.register(make_dummy_tool())

        tools = ToolRegistry.list_for_llm([UserRole.PQE])
        tool = tools[0]

        assert "name" in tool
        assert "description" in tool
        assert "parameters" in tool
        assert tool["parameters"]["type"] == "object"
        assert "query" in tool["parameters"]["properties"]


# ===================================================================
# Test 5: list filters by purity
# ===================================================================

class TestListFiltersByPurity:
    def test_list_filters_by_purity(self):
        ToolRegistry.register(make_dummy_tool("readonly_tool"))
        ToolRegistry.register(make_mutating_tool("mutating_tool"))

        # Filter for readonly only
        readonly = ToolRegistry.list_for_llm([UserRole.PQE, UserRole.ADMIN], purity="readonly")
        assert len(readonly) == 1
        assert readonly[0]["name"] == "readonly_tool"

        # Filter for mutating only
        mutating = ToolRegistry.list_for_llm([UserRole.PQE, UserRole.ADMIN], purity="mutating")
        assert len(mutating) == 1
        assert mutating[0]["name"] == "mutating_tool"

    def test_list_external_purity(self):
        external_tool = ToolDefinition(
            name="external_tool",
            description="Calls external API",
            category="mes",
            purity="external",
            func=dummy_tool_func,
            required_roles=[UserRole.PQE],
            parameter_schema=DummyParams,
        )
        ToolRegistry.register(external_tool)

        ext = ToolRegistry.list_for_llm([UserRole.PQE], purity="external")
        assert len(ext) == 1
        assert ext[0]["name"] == "external_tool"

    def test_list_purity_and_role_intersection(self):
        ToolRegistry.register(make_dummy_tool("pqe_readonly_tool"))
        ToolRegistry.register(make_mutating_tool("admin_mutating_tool"))

        # PQE + mutating = empty
        pqe_mutating = ToolRegistry.list_for_llm([UserRole.PQE], purity="mutating")
        assert len(pqe_mutating) == 0

        # ADMIN + readonly = empty
        admin_readonly = ToolRegistry.list_for_llm([UserRole.ADMIN], purity="readonly")
        assert len(admin_readonly) == 0


# ===================================================================
# Test 6: list_readonly shortcut
# ===================================================================

class TestListReadonlyShortcut:
    def test_list_readonly_shortcut(self):
        ToolRegistry.register(make_dummy_tool("readonly_tool"))
        ToolRegistry.register(make_mutating_tool("mutating_tool"))

        result = ToolRegistry.list_readonly([UserRole.PQE, UserRole.ADMIN])
        assert len(result) == 1
        assert result[0]["name"] == "readonly_tool"


# ===================================================================
# Test 7: execute success
# ===================================================================

class TestExecuteSuccess:
    @pytest.mark.asyncio
    async def test_execute_success(self):
        ToolRegistry.register(make_dummy_tool())
        context = make_pqe_context()

        result = await ToolRegistry.execute(
            "dummy_tool",
            {"query": "test query"},
            context,
        )

        assert result == {"result": "test query", "factory": "lonhua"}

    @pytest.mark.asyncio
    async def test_execute_mutating_tool(self):
        ToolRegistry.register(make_mutating_tool())
        context = ToolExecutionContext(
            user_id="admin1",
            factory_id="lonhua",
            user_roles=[UserRole.ADMIN],
        )

        result = await ToolRegistry.execute(
            "mutating_tool",
            {"query": "update"},
            context,
        )

        assert result == {"status": "updated", "query": "update"}

    @pytest.mark.asyncio
    async def test_execute_with_different_factory(self):
        ToolRegistry.register(make_dummy_tool())
        context = ToolExecutionContext(
            user_id="u2",
            factory_id="fremont",
            user_roles=[UserRole.PQE],
        )

        result = await ToolRegistry.execute(
            "dummy_tool",
            {"query": "factory test"},
            context,
        )

        assert result["factory"] == "fremont"


# ===================================================================
# Test 8: execute permission denied
# ===================================================================

class TestExecutePermissionDenied:
    @pytest.mark.asyncio
    async def test_execute_permission_denied(self):
        ToolRegistry.register(make_dummy_tool())  # requires PQE
        context = ToolExecutionContext(
            user_id="viewer1",
            factory_id="lonhua",
            user_roles=[UserRole.VIEWER],
        )

        with pytest.raises(PermissionException) as exc_info:
            await ToolRegistry.execute("dummy_tool", {"query": "test"}, context)

        assert exc_info.value.code == "TOOL_DENIED"
        assert "dummy_tool" in exc_info.value.message

    @pytest.mark.asyncio
    async def test_execute_permission_denied_empty_roles(self):
        ToolRegistry.register(make_dummy_tool())  # requires PQE
        context = ToolExecutionContext(
            user_id="noone",
            factory_id="lonhua",
            user_roles=[],
        )

        with pytest.raises(PermissionException) as exc_info:
            await ToolRegistry.execute("dummy_tool", {"query": "test"}, context)

        assert exc_info.value.code == "TOOL_DENIED"


# ===================================================================
# Test 9: execute nonexistent tool
# ===================================================================

class TestExecuteNonexistent:
    @pytest.mark.asyncio
    async def test_execute_nonexistent_tool(self):
        context = make_pqe_context()

        with pytest.raises(AgentException) as exc_info:
            await ToolRegistry.execute("ghost_tool", {"query": "test"}, context)

        assert exc_info.value.code == "TOOL_NOT_FOUND"
        assert "ghost_tool" in exc_info.value.message


# ===================================================================
# Test 10: clear and count
# ===================================================================

class TestClearAndCount:
    def test_clear_and_count(self):
        assert ToolRegistry.count() == 0

        ToolRegistry.register(make_dummy_tool("tool_a"))
        ToolRegistry.register(make_dummy_tool("tool_b"))
        assert ToolRegistry.count() == 2

        ToolRegistry.clear()
        assert ToolRegistry.count() == 0

    def test_clear_then_register_is_idempotent(self):
        ToolRegistry.register(make_dummy_tool())
        ToolRegistry.clear()
        assert ToolRegistry.count() == 0

        # Should be able to re-register after clearing
        ToolRegistry.register(make_dummy_tool())
        assert ToolRegistry.count() == 1


# ===================================================================
# Extra: Exercise all ToolPurity values explicitly
# ===================================================================

class TestPurityValues:
    def test_all_purity_values_accepted(self):
        for purity in ("readonly", "mutating", "external"):
            tool = ToolDefinition(
                name=f"tool_{purity}",
                description=f"Tool with {purity} purity",
                category="graph",
                purity=purity,
                func=dummy_tool_func,
                required_roles=[UserRole.PQE],
                parameter_schema=DummyParams,
            )
            ToolRegistry.register(tool)
            retrieved = ToolRegistry.get(f"tool_{purity}")
            assert retrieved.purity == purity


# ===================================================================
# Extra: Edge cases
# ===================================================================

class TestEdgeCases:
    def test_list_for_llm_empty_registry(self):
        result = ToolRegistry.list_for_llm([UserRole.PQE])
        assert result == []

    def test_list_readonly_empty_registry(self):
        result = ToolRegistry.list_readonly([UserRole.PQE])
        assert result == []

    def test_multiple_tools_same_role(self):
        ToolRegistry.register(make_dummy_tool("tool_1"))
        ToolRegistry.register(
            ToolDefinition(
                name="tool_2",
                description="Another PQE tool",
                category="rag",
                purity="readonly",
                func=dummy_tool_func,
                required_roles=[UserRole.PQE],
                parameter_schema=DummyParams,
            )
        )
        tools = ToolRegistry.list_for_llm([UserRole.PQE])
        assert len(tools) == 2

    def test_operator_role_visibility(self):
        """Tools requiring OPERATOR should be visible to OPERATOR role users."""
        ToolRegistry.register(
            ToolDefinition(
                name="operator_tool",
                description="Tool for operators",
                category="mes",
                purity="readonly",
                func=dummy_tool_func,
                required_roles=[UserRole.OPERATOR],
                parameter_schema=DummyParams,
            )
        )
        tools = ToolRegistry.list_for_llm([UserRole.OPERATOR])
        assert len(tools) == 1
        assert tools[0]["name"] == "operator_tool"

        # VIEWER should NOT see operator tool
        tools = ToolRegistry.list_for_llm([UserRole.VIEWER])
        assert len(tools) == 0
