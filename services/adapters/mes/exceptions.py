"""adapters/mes/exceptions.py — MES-specific exception hierarchy (v1.0.0)"""


class MESAdapterError(Exception):
    """MES 适配器异常基类，所有 MES 适配器失败异常的父类。

    Attributes:
        adapter_name: 发生异常的适配器名称。
        factory_id: 发生异常的工厂标识符。
    """

    def __init__(self, message: str, adapter_name: str = "", factory_id: str = ""):
        """初始化 MES 适配器异常。

        Args:
            message: 异常描述消息。
            adapter_name: 适配器名称。
            factory_id: 工厂标识符。
        """
        self.adapter_name = adapter_name
        self.factory_id = factory_id
        super().__init__(f"[{adapter_name}][{factory_id}] {message}")


class MESConnectionError(MESAdapterError):
    """MES 连接异常，无法连接到 MES API（网络、DNS、TLS 错误）。"""


class MESAuthenticationError(MESAdapterError):
    """MES 认证异常（令牌过期、无效凭证）。"""


class MESTimeoutError(MESAdapterError):
    """MES 请求超时异常。"""


class MESCircuitBreakerOpenError(MESAdapterError):
    """MES 熔断器打开异常，请求被阻止以保护系统。"""


class MESDataMappingError(MESAdapterError):
    """MES 数据映射异常，无法将原始数据映射到 DTO（模式不匹配或字段缺失）。"""


class MESRateLimitError(MESAdapterError):
    """MES API 请求频率超限异常。"""


class MESValidationError(MESAdapterError):
    """MES 数据校验异常，返回数据未通过预期模式的验证。"""
