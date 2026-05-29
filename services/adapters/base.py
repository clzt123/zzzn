"""adapters/base.py — abstract MES adapter interface"""
from abc import ABC, abstractmethod


class BaseMESAdapter(ABC):
    @abstractmethod
    async def get_work_order(self, wo_number: str) -> dict: ...

    @abstractmethod
    async def get_material_batch(self, batch_number: str) -> dict: ...

    @abstractmethod
    async def get_equipment_status(self, equipment_code: str) -> dict: ...

    @abstractmethod
    async def get_inspection_results(self, wo_number: str) -> list[dict]: ...
