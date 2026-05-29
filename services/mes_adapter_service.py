"""services/mes_adapter_service.py â?MES adapter service with factory-aware operations"""
from services.adapters.base import BaseMESAdapter


class MESAdapterService:
    def __init__(self, adapter: BaseMESAdapter):
        self._adapter = adapter

    async def get_work_order(self, wo_number: str) -> dict:
        return await self._adapter.get_work_order(wo_number)

    async def get_material_batch(self, batch_number: str) -> dict:
        return await self._adapter.get_material_batch(batch_number)

    async def get_equipment_status(self, equipment_code: str) -> dict:
        return await self._adapter.get_equipment_status(equipment_code)

    async def get_inspection_results(self, wo_number: str) -> list[dict]:
        return await self._adapter.get_inspection_results(wo_number)
