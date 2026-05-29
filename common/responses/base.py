"""common/responses/base.py — unified API response format"""
from typing import Generic, TypeVar
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import uuid

T = TypeVar("T")


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict | None = None


class APIResponse(BaseModel, Generic[T]):
    success: bool
    code: str
    message: str = ""
    data: T | None = None
    error: ErrorDetail | None = None
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def ok(cls, data: T, message: str = "") -> "APIResponse[T]":
        return cls(success=True, code="OK", message=message, data=data)

    @classmethod
    def fail(cls, error: ErrorDetail) -> "APIResponse":
        return cls(success=False, code="ERROR", error=error)
