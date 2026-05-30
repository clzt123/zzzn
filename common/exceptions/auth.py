"""common.exceptions.auth — 权限异常类。

用于表示权限校验失败、未授权访问等认证授权相关错误。
"""

from common.exceptions.base import QualityPlatformException


class PermissionException(QualityPlatformException):
    """权限异常类。

    用于表示认证授权过程中产生的错误，如权限不足、令牌无效、访问被拒绝等。
    """
    pass
