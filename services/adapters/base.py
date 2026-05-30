"""adapters/base.py — abstract MES adapter interface"""
from abc import ABC, abstractmethod


class BaseMESAdapter(ABC):
    """MES 适配器抽象基类，定义所有 MES 适配器必须实现的接口。

    所有 MES 适配器（Foxconn、SAP ME、Mock 等）都继承此类，
    并实现以下四个抽象方法。
    """

    @abstractmethod
    async def get_work_order(self, wo_number: str) -> dict:
        """获取工单详情。

        Args:
            wo_number: 工单号。

        Returns:
            dict: 工单详情字典。
        """
        ...

    @abstractmethod
    async def get_material_batch(self, batch_number: str) -> dict:
        """获取物料批次信息。

        Args:
            batch_number: 物料批次号。

        Returns:
            dict: 物料批次详情字典。
        """
        ...

    @abstractmethod
    async def get_equipment_status(self, equipment_code: str) -> dict:
        """获取设备当前状态。

        Args:
            equipment_code: 设备编码。

        Returns:
            dict: 设备状态字典。
        """
        ...

    @abstractmethod
    async def get_inspection_results(self, wo_number: str) -> list[dict]:
        """获取工单的检验结果列表。

        Args:
            wo_number: 工单号。

        Returns:
            list[dict]: 检验结果记录列表。
        """
        ...
