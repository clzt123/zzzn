"""common/responses/base.py — 统一 API 响应格式。

定义标准化的 API 响应模型，包括成功响应和错误响应的封装，
支持泛型数据负载和链路追踪标识。
"""

from typing import Generic, TypeVar
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import uuid

T = TypeVar("T")


class ErrorDetail(BaseModel):
    """API 错误详情模型。

    Attributes:
        code: 错误码，用于前端或程序化识别。
        message: 人类可读的错误消息。
        details: 可选的错误详情字典。
    """
    code: str
    message: str
    details: dict | None = None


class APIResponse(BaseModel, Generic[T]):
    """统一 API 响应模型，支持泛型数据负载。

    Attributes:
        success: 请求是否成功。
        code: 响应码，成功时为 "OK"，失败时通常为 "ERROR"。
        message: 可选的响应消息。
        data: 泛型数据负载，仅在成功时有效。
        error: 错误详情，仅在失败时有效。
        trace_id: 请求追踪ID，默认生成 UUID4。
        timestamp: 响应时间戳。
    """
    success: bool
    code: str
    message: str = ""
    data: T | None = None
    error: ErrorDetail | None = None
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def ok(cls, data: T, message: str = "") -> "APIResponse[T]":
        """创建成功响应。

        Args:
            data: 响应数据负载。
            message: 可选的响应消息。

        Returns:
            设置 success=True, code="OK" 的 APIResponse 实例。
        """
        return cls(success=True, code="OK", message=message, data=data)

    @classmethod
    def fail(cls, error: ErrorDetail) -> "APIResponse":
        """创建错误响应。

        Args:
            error: 错误详情对象。

        Returns:
            设置 success=False, code="ERROR" 的 APIResponse 实例。
        """
        return cls(success=False, code="ERROR", error=error)
