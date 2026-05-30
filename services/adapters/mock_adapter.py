import random
from services.adapters.base import BaseMESAdapter


class MockMESAdapter(BaseMESAdapter):
    """Mock MES 适配器，用于开发和测试环境。

    返回硬编码的模拟数据，不需要连接真实的 MES 系统。
    """

    async def get_work_order(self, wo_number: str) -> dict:
        """返回模拟工单数据。

        Args:
            wo_number: 工单号。

        Returns:
            dict: 模拟工单详情字典。
        """
        return {
            "wo_number": wo_number,
            "product_code": "PCB-001",
            "quantity": 5000,
            "status": "active",
        }

    async def get_material_batch(self, batch_number: str) -> dict:
        """返回模拟物料批次数据。

        Args:
            batch_number: 物料批次号。

        Returns:
            dict: 模拟物料批次详情字典。
        """
        return {
            "batch_number": batch_number,
            "material_code": "MAT-001",
            "supplier": "Supplier-A",
            "received_qty": 10000,
        }

    async def get_equipment_status(self, equipment_code: str) -> dict:
        """返回模拟设备状态数据，状态随机选择。

        Args:
            equipment_code: 设备编码。

        Returns:
            dict: 模拟设备状态字典。
        """
        return {
            "equipment_code": equipment_code,
            "status": random.choice(["running", "idle", "maintenance"]),
            "last_calibration": "2024-01-15",
        }

    async def get_inspection_results(self, wo_number: str) -> list[dict]:
        """返回模拟检验结果列表。

        Args:
            wo_number: 工单号。

        Returns:
            list[dict]: 模拟检验结果记录列表。
        """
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
