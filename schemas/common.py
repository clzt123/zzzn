"""schemas/common.py — 通用 API 数据模型 (v1.0.0)

本模块定义了跨领域共享的基础 Pydantic 模型，包括:
    - PaginatedResponse: 泛型分页响应包装器
    - DateRangeFilter: 时间范围筛选器
    - FactoryContext: 工厂上下文标识

这些模型被其他 Schema 模块和 API 路由层广泛复用。
"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Generic, TypeVar

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """通用分页响应模型。

    使用泛型 T 包装任意类型的分页列表数据，适用于所有需要分页返回的 API 端点。

    属性:
        items: 当前页的数据项列表，类型为 list[T]。
        total: 符合条件的总记录数。
        page: 当前页码（从1开始）。
        page_size: 每页包含的记录数量。
    """
    items: list[T]
    total: int
    page: int
    page_size: int


class DateRangeFilter(BaseModel):
    """日期范围筛选器模型。

    用于 API 查询中按时间范围过滤数据。两个字段均为可选，
    允许只指定起始时间、只指定结束时间、同时指定或都不指定。

    属性:
        start: 筛选的起始日期时间，为 None 时表示不限制起始时间。
        end: 筛选的结束日期时间，为 None 时表示不限制结束时间。
    """
    start: datetime | None = None
    end: datetime | None = None


class FactoryContext(BaseModel):
    """工厂上下文模型。

    用于标识当前请求所属的工厂/厂区，支持多工厂租户隔离。

    属性:
        factory_id: 工厂唯一标识符，如 "lonhua"、"zhengzhou" 等。
    """
    factory_id: str
