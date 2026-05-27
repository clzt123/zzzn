"""tools.graph_tools — Graph-based trace, similarity, and equipment risk tools"""

from tools.graph_tools.batch_trace import register_batch_trace_tool
from tools.graph_tools.similar_defects import register_similar_defects_tool
from tools.graph_tools.equipment_risk import register_equipment_risk_tool


def register_graph_tools() -> None:
    """Register all graph tools with the ToolRegistry."""
    register_batch_trace_tool()
    register_similar_defects_tool()
    register_equipment_risk_tool()
