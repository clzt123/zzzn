"""domain/quality/value_objects.py — 不可变领域值对象。

本模块定义了质量领域中的不可变值对象，使用 Pydantic 模型确保数据完整性和验证。
值对象通过其属性值来标识，不具有独立生命周期。
"""

from pydantic import BaseModel, Field
from datetime import datetime


class DefectCode(BaseModel):
    """缺陷编码值对象。

    格式要求：D-开头，后跟3-5位数字（如 D-001）。
    """

    code: str = Field(..., pattern=r"^D-\d{3,5}$")

    def __str__(self) -> str:
        """返回缺陷编码的字符串表示。

        Returns:
            str: 缺陷编码字符串。
        """
        return self.code


class BatchNumber(BaseModel):
    """批次编号值对象。

    长度限制：3-50个字符。
    """

    value: str = Field(..., min_length=3, max_length=50)

    def __str__(self) -> str:
        """返回批次编号的字符串表示。

        Returns:
            str: 批次编号字符串。
        """
        return self.value


class WorkOrderNumber(BaseModel):
    """工单编号值对象。

    长度限制：5-50个字符。
    """

    value: str = Field(..., min_length=5, max_length=50)

    def __str__(self) -> str:
        """返回工单编号的字符串表示。

        Returns:
            str: 工单编号字符串。
        """
        return self.value


class DateRange(BaseModel):
    """日期区间值对象。

    用于表示查询或统计的起止日期范围。
    """

    start: datetime
    """起始日期时间。"""

    end: datetime
    """结束日期时间。"""

    def contains(self, dt: datetime) -> bool:
        """判断指定日期时间是否在区间内。

        Args:
            dt: 待判断的日期时间。

        Returns:
            bool: 若 dt 在 [start, end] 区间内则为 True，否则为 False。
        """
        return self.start <= dt <= self.end
