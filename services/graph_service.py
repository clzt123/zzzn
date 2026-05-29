"""services/graph_service.py"""
from services.base import BaseService


class GraphService(BaseService):
    async def trace_batch(self, batch_number: str) -> list[dict]:
        return await self.uow.repositories.trace_graph.trace_batch_impact(batch_number)

    async def find_similar_defects(self, defect_type: str, station: str, limit: int = 10) -> list[dict]:
        return await self.uow.repositories.trace_graph.find_similar_defects(defect_type, station, limit)

    async def find_equipment_risk(self, equipment_code: str, limit: int = 20) -> list[dict]:
        return await self.uow.repositories.risk_graph.find_equipment_defect_history(equipment_code, limit)
