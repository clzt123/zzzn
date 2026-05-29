"""adapters/mock_adapter.py â?mock MES adapter for development and testing"""
import random
from services.adapters.base import BaseMESAdapter


class MockMESAdapter(BaseMESAdapter):
    async def get_work_order(self, wo_number: str) -> dict:
        return {
            "wo_number": wo_number,
            "product_code": "PCB-001",
            "quantity": 5000,
            "status": "active",
        }

    async def get_material_batch(self, batch_number: str) -> dict:
        return {
            "batch_number": batch_number,
            "material_code": "MAT-001",
            "supplier": "Supplier-A",
            "received_qty": 10000,
        }

    async def get_equipment_status(self, equipment_code: str) -> dict:
        return {
            "equipment_code": equipment_code,
            "status": random.choice(["running", "idle", "maintenance"]),
            "last_calibration": "2024-01-15",
        }

    async def get_inspection_results(self, wo_number: str) -> list[dict]:
        return [
            {
                "inspection_type": "AOI",
                "result": "pass",
                "defect_count": 0,
                "timestamp": "2024-06-01T10:00:00Z",
            },
            {
                "inspection_type": "SPI",
                "result": "fail",
                "defect_count": 3,
                "timestamp": "2024-06-01T09:30:00Z",
            },
        ]
