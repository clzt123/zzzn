"""tools.mes_tools — MES integration tools for work orders, material batches, and equipment status"""

from tools.mes_tools.work_order_query import register_work_order_query_tool
from tools.mes_tools.material_batch_query import register_material_batch_query_tool
from tools.mes_tools.equipment_status import register_equipment_status_tool


def register_mes_tools() -> None:
    """Register all MES tools with the ToolRegistry."""
    register_work_order_query_tool()
    register_material_batch_query_tool()
    register_equipment_status_tool()
