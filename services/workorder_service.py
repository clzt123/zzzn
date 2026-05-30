"""services/workorder_service.py"""
from services.base import BaseService


class WorkOrderService(BaseService):
    """工单服务，提供工单的查询功能。

    继承自 BaseService，通过 self.repos.workorder 访问工单仓库。
    """

    async def find_by_wo_number(self, wo_number: str) -> dict | None:
        """根据工单号查询工单记录。

        Args:
            wo_number: 工单号。

        Returns:
            dict | None: 工单记录字典，如果未找到则返回 None。
        """
        wo = await self.repos.workorder.find_by_wo_number(wo_number)
        if not wo:
            return None
        return self._to_dict(wo)

    async def find_active(self, limit: int = 100) -> list[dict]:
        """查询当前活跃（未完成）的工单列表。

        Args:
            limit: 返回的最大记录数，默认 100。

        Returns:
            list[dict]: 活跃工单记录列表。
        """
        wos = await self.repos.workorder.find_active(limit=limit)
        return [self._to_dict(w) for w in wos]

    def _to_dict(self, wo) -> dict:
        """将工单实体对象转换为字典。

        Args:
            wo: 工单 ORM 实体对象。

        Returns:
            dict: 工单记录字典。
        """
        return {
            "id": str(wo.id) if wo.id else None,
            "wo_number": wo.wo_number,
            "product_code": wo.product_code,
            "quantity": wo.quantity,
            "status": wo.status,
            "production_line": wo.production_line,
            "factory_id": wo.factory_id,
        }
