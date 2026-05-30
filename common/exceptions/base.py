"""common.exceptions.base — 平台基础异常类。

定义质量AI协作平台所有异常的基类，提供统一的错误码、错误消息和详情字段。
"""


class QualityPlatformException(Exception):
    """平台基础异常类，所有业务异常均继承自此类。

    Attributes:
        code: 错误码，用于前端或程序化识别错误类型。
        message: 人类可读的错误消息。
        details: 附加的错误详情字典，用于传递结构化错误信息。
    """

    def __init__(self, code: str, message: str, details: dict | None = None):
        """初始化平台异常。

        Args:
            code: 错误码字符串。
            message: 错误消息字符串。
            details: 可选的错误详情字典。
        """
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(f"[{code}] {message}")
