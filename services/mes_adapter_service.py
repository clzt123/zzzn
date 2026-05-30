from services.adapters.base import BaseMESAdapter


class MESAdapterService:
    """MES 适配器服务，提供工厂感知的 MES 操作封装。

    将具体的 MES 适配器实例（如 Foxconn、SAP ME 等）包装为统一的服务接口，
    对外提供工单查询、物料批次查询、设备状态查询和检验结果查询。

    Attributes:
        _adapter: 具体的 MES 适配器实例（BaseMESAdapter 子类）。
    """

    def __init__(self, adapter: BaseMESAdapter):
        """初始化 MES 适配器服务。

        Args:
            adapter: 具体的 MES 适配器实例。
        """
        self._adapter = adapter

    async def get_work_order(self, wo_number: str) -> dict:
        """根据工单号查询工单详情。

        Args:
            wo_number: 工单号。

        Returns:
            dict: 工单详情字典。
        """
        return await self._adapter.get_work_order(wo_number)

    async def get_material_batch(self, batch_number: str) -> dict:
        """根据批次号查询物料批次信息。

        Args:
            batch_number: 物料批次号。

        Returns:
            dict: 物料批次详情字典。
        """
        return await self._adapter.get_material_batch(batch_number)

    async def get_equipment_status(self, equipment_code: str) -> dict:
        """查询指定设备的当前状态。

        Args:
            equipment_code: 设备编码。

        Returns:
            dict: 设备状态字典。
        """
        return await self._adapter.get_equipment_status(equipment_code)

    async def get_inspection_results(self, wo_number: str) -> list[dict]:
        """查询指定工单的检验结果列表。

        Args:
            wo_number: 工单号。

        Returns:
            list[dict]: 检验结果记录列表。
        """
        return await self._adapter.get_inspection_results(wo_number)
