"""tools.sql_tools — Pre-approved SQL query executor tool"""

from tools.sql_tools.query_executor import register_query_executor_tool


def register_sql_tools() -> None:
    """Register all SQL tools with the ToolRegistry."""
    register_query_executor_tool()
