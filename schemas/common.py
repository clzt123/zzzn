"""schemas/common.py — common API schemas (v1.0.0)"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Generic, TypeVar

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int


class DateRangeFilter(BaseModel):
    start: datetime | None = None
    end: datetime | None = None


class FactoryContext(BaseModel):
    factory_id: str
