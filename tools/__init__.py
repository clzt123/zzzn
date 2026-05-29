"""tools package — Tool Registry, base definitions, and all tool implementations"""

from tools.base import ToolDefinition, ToolPurity, RetryPolicy
from tools.registry import ToolRegistry, ToolExecutionContext


def register_all_tools() -> None:
    """Register all tools across all categories.

    Called during application startup (Phase 7 wiring).
    Each tool category's __init__ module registers its own tools.
    """
    from tools.graph_tools import register_graph_tools
    from tools.rag_tools import register_rag_tools
    from tools.sql_tools import register_sql_tools
    from tools.mes_tools import register_mes_tools
    from tools.alert_tools import register_alert_tools

    register_graph_tools()
    register_rag_tools()
    register_sql_tools()
    register_mes_tools()
    register_alert_tools()
