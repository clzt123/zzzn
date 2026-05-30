"""common.exceptions.business — 业务异常类。

用于表示业务逻辑校验失败、业务规则违反等场景。
"""

from common.exceptions.base import QualityPlatformException


class BusinessException(QualityPlatformException):
    """业务异常类。

    用于表示业务逻辑层产生的错误，如数据校验失败、业务规则不满足等。
    """
    pass
