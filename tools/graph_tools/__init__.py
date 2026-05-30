"""图工具模块。

提供基于 Neo4j 图数据库的工具：批次追溯、相似缺陷查找和设备风险评估。
"""

from tools.graph_tools.batch_trace import register_batch_trace_tool
from tools.graph_tools.similar_defects import register_similar_defects_tool
from tools.graph_tools.equipment_risk import register_equipment_risk_tool


def register_graph_tools() -> None:
    """向 ToolRegistry 注册所有图工具。"""
    register_batch_trace_tool()
    register_similar_defects_tool()
    register_equipment_risk_tool()
