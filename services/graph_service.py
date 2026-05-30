"""services/graph_service.py"""
from services.base import BaseService


class GraphService(BaseService):
    """图服务，通过知识图谱提供物料追溯、相似缺陷查找和设备风险评估。

    继承自 BaseService，利用追踪图（trace_graph）和风险图（risk_graph）仓库
    进行图数据查询和分析。
    """

    async def trace_batch(self, batch_number: str) -> list[dict]:
        """追溯物料批次在生产过程中的完整链路影响。

        Args:
            batch_number: 物料批次号。

        Returns:
            list[dict]: 批次影响链路节点列表。
        """
        return await self.uow.repositories.trace_graph.trace_batch_impact(batch_number)

    async def find_similar_defects(self, defect_type: str, station: str, limit: int = 10) -> list[dict]:
        """根据缺陷类型和工位查找相似的历史缺陷记录。

        Args:
            defect_type: 缺陷类型。
            station: 工位名称。
            limit: 返回的最大记录数，默认 10。

        Returns:
            list[dict]: 相似缺陷记录列表。
        """
        return await self.uow.repositories.trace_graph.find_similar_defects(defect_type, station, limit)

    async def find_equipment_risk(self, equipment_code: str, limit: int = 20) -> list[dict]:
        """查询指定设备的历史缺陷记录以评估设备风险。

        Args:
            equipment_code: 设备编码。
            limit: 返回的最大记录数，默认 20。

        Returns:
            list[dict]: 设备历史缺陷记录列表。
        """
        return await self.uow.repositories.risk_graph.find_equipment_defect_history(equipment_code, limit)
