from services.adapters.base import BaseMESAdapter


class SAPMEAdapter(BaseMESAdapter):
    """SAP ME 适配器存根，生产环境实现的占位符。

    定义了 SAP ME 集成的接口和配置，但具体 API 调用尚未实现。

    Attributes:
        base_url: SAP ME API 的基础 URL。
        api_key: API 认证密钥。
    """

    def __init__(self, base_url: str, api_key: str):
        """初始化 SAP ME 适配器。

        Args:
            base_url: SAP ME API 的基础 URL。
            api_key: API 认证密钥。
        """
        self.base_url = base_url
        self.api_key = api_key

    async def get_work_order(self, wo_number: str) -> dict:
        """获取工单详情（尚未实现）。

        Args:
            wo_number: 工单号。

        Returns:
            dict: 工单详情字典。

        Raises:
            NotImplementedError: SAP ME 适配器尚未实现。
        """
        # TODO: Implement SAP ME API integration
        raise NotImplementedError("SAP ME adapter not yet implemented")

    async def get_material_batch(self, batch_number: str) -> dict:
        """获取物料批次信息（尚未实现）。

        Args:
            batch_number: 物料批次号。

        Returns:
            dict: 物料批次详情字典。

        Raises:
            NotImplementedError: SAP ME 适配器尚未实现。
        """
        raise NotImplementedError("SAP ME adapter not yet implemented")

    async def get_equipment_status(self, equipment_code: str) -> dict:
        """获取设备当前状态（尚未实现）。

        Args:
            equipment_code: 设备编码。

        Returns:
            dict: 设备状态字典。

        Raises:
            NotImplementedError: SAP ME 适配器尚未实现。
        """
        raise NotImplementedError("SAP ME adapter not yet implemented")

    async def get_inspection_results(self, wo_number: str) -> list[dict]:
        """获取工单的检验结果列表（尚未实现）。

        Args:
            wo_number: 工单号。

        Returns:
            list[dict]: 检验结果记录列表。

        Raises:
            NotImplementedError: SAP ME 适配器尚未实现。
        """
        raise NotImplementedError("SAP ME adapter not yet implemented")
