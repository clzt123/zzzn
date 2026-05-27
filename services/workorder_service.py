"""services/workorder_service.py"""
from services.base import BaseService


class WorkOrderService(BaseService):
    async def find_by_wo_number(self, wo_number: str) -> dict | None:
        wo = await self.repos.workorder.find_by_wo_number(wo_number)
        if not wo:
            return None
        return self._to_dict(wo)

    async def find_active(self, limit: int = 100) -> list[dict]:
        wos = await self.repos.workorder.find_active(limit=limit)
        return [self._to_dict(w) for w in wos]

    def _to_dict(self, wo) -> dict:
        return {
            "id": str(wo.id) if wo.id else None,
            "wo_number": wo.wo_number,
            "product_code": wo.product_code,
            "quantity": wo.quantity,
            "status": wo.status,
            "production_line": wo.production_line,
            "factory_id": wo.factory_id,
        }
