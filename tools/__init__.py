"""工具模块。

提供工具注册表（ToolRegistry）、基础定义（ToolDefinition）和所有工具实现。
工具按类别组织：graph_tools、rag_tools、sql_tools、mes_tools、alert_tools。
"""

from tools.base import ToolDefinition, ToolPurity, RetryPolicy
from tools.registry import ToolRegistry, ToolExecutionContext


def register_all_tools() -> None:
    """注册所有类别的工具。

    在应用启动时调用（Phase 7 接线阶段）。
    每个工具类别的 __init__ 模块负责注册自己的工具。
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
