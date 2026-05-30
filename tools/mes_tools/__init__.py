"""MES 集成工具模块。

提供与制造执行系统（MES）集成的工具：工单查询、物料批次查询和设备状态查询。
"""

from tools.mes_tools.work_order_query import register_work_order_query_tool
from tools.mes_tools.material_batch_query import register_material_batch_query_tool
from tools.mes_tools.equipment_status import register_equipment_status_tool


def register_mes_tools() -> None:
    """向 ToolRegistry 注册所有 MES 工具。"""
    register_work_order_query_tool()
    register_material_batch_query_tool()
    register_equipment_status_tool()
