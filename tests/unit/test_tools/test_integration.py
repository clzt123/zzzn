"""tests/unit/test_tools/test_integration.py — Integrated registration test for ALL tools"""

import pytest

from domain.quality.enums import UserRole
from tools.registry import ToolRegistry
from tools import register_all_tools


@pytest.fixture(autouse=True)
def _clear_registry():
    """Ensure a clean registry before every test."""
    ToolRegistry.clear()
    yield
    ToolRegistry.clear()


class TestAllToolsIntegration:
    """Verify that register_all_tools() registers all 11 tools correctly."""

    def test_total_tool_count(self):
        register_all_tools()
        assert ToolRegistry.count() == 11

    def test_all_tool_names_match_convention(self):
        """Every tool must follow the category.tool_name naming convention."""
        register_all_tools()
        # Get tool names by listing for admin (who has access to everything)
        admin_tools = ToolRegistry.list_for_llm([
            UserRole.ADMIN, UserRole.PQE, UserRole.SQE, UserRole.NPI_ENGINEER,
            UserRole.QUALITY_SUPERVISOR, UserRole.QUALITY_DIRECTOR,
            UserRole.OPERATOR, UserRole.VIEWER,
        ])
        for tool in admin_tools:
            name = tool["name"]
            assert "." in name, f"Tool '{name}' does not follow category.name convention"
            category, tool_name = name.split(".", 1)
            assert category in ("graph", "rag", "sql", "mes", "alert"), \
                f"Unknown category '{category}' for tool '{name}'"
            assert len(tool_name) > 0, f"Empty tool name suffix in '{name}'"

    def test_expected_tool_names(self):
        register_all_tools()
        expected = {
            "graph.batch_trace",
            "graph.similar_defects",
            "graph.equipment_risk",
            "rag.sop_search",
            "rag.fmea_search",
            "rag.quality_qa",
            "sql.query_executor",
            "mes.work_order_query",
            "mes.material_batch_query",
            "mes.equipment_status",
            "alert.risk_assess",
        }
        # collect all registered tool names
        all_tools = ToolRegistry.list_for_llm([
            UserRole.ADMIN, UserRole.PQE, UserRole.SQE, UserRole.NPI_ENGINEER,
            UserRole.QUALITY_SUPERVISOR, UserRole.QUALITY_DIRECTOR,
            UserRole.OPERATOR, UserRole.VIEWER,
        ])
        actual = {t["name"] for t in all_tools}
        # Note: we expect 11 unique names (not 13 because count / list_for_llm may differ
        # if all tools visible to these roles); the count() includes all registered tools
        missing = expected - actual
        assert not missing, f"Missing tool names: {missing}"

    def test_graph_tools_count(self):
        register_all_tools()
        graph_tools = ToolRegistry.list_for_llm([UserRole.ADMIN], purity="readonly")
        graph_names = {t["name"] for t in graph_tools if t["name"].startswith("graph.")}
        assert len(graph_names) >= 3

    def test_rag_tools_count(self):
        register_all_tools()
        rag_tools = ToolRegistry.list_for_llm([UserRole.ADMIN], purity="readonly")
        rag_names = {t["name"] for t in rag_tools if t["name"].startswith("rag.")}
        assert len(rag_names) >= 3

    def test_sql_tools_count(self):
        register_all_tools()
        sql_tools = ToolRegistry.list_for_llm([UserRole.ADMIN])
        sql_names = {t["name"] for t in sql_tools if t["name"].startswith("sql.")}
        assert len(sql_names) >= 1

    def test_mes_tools_existence(self):
        register_all_tools()
        mes_tools = ToolRegistry.list_for_llm([UserRole.ADMIN, UserRole.PQE], purity="external")
        mes_names = {t["name"] for t in mes_tools if t["name"].startswith("mes.")}
        assert len(mes_names) == 3

    def test_alert_tools_count(self):
        register_all_tools()
        alert_tools = ToolRegistry.list_for_llm([UserRole.ADMIN], purity="readonly")
        alert_names = {t["name"] for t in alert_tools if t["name"].startswith("alert.")}
        assert len(alert_names) >= 1

    def test_all_purities_present(self):
        register_all_tools()
        # There should be at least some readonly, external
        all_tools = ToolRegistry.list_for_llm([
            UserRole.ADMIN, UserRole.PQE, UserRole.SQE, UserRole.NPI_ENGINEER,
            UserRole.QUALITY_SUPERVISOR, UserRole.QUALITY_DIRECTOR,
            UserRole.OPERATOR, UserRole.VIEWER,
        ])
        # Check that external tools are filterable
        external = ToolRegistry.list_for_llm([
            UserRole.ADMIN, UserRole.PQE,
        ], purity="external")
        assert len(external) > 0

        readonly = ToolRegistry.list_for_llm([
            UserRole.ADMIN, UserRole.PQE, UserRole.VIEWER, UserRole.OPERATOR,
            UserRole.QUALITY_SUPERVISOR,
        ], purity="readonly")
        assert len(readonly) > 0
