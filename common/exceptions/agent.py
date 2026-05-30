"""common.exceptions.agent — AI代理异常类。

用于表示AI代理执行过程中的错误，如工具调用失败、推理超时、模型返回异常等。
"""

from common.exceptions.base import QualityPlatformException


class AgentException(QualityPlatformException):
    """AI代理异常类。

    用于表示AI代理（Agent）执行过程中产生的错误，如 LLM 调用失败、工具执行异常等。
    """
    pass
