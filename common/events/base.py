"""common/events/base.py — 领域事件基类定义。

定义所有领域事件的基础数据模型，包含事件标识、类型、工厂ID和时间戳等公共字段。
"""

from pydantic import BaseModel, Field
from datetime import datetime, timezone
import uuid


class DomainEvent(BaseModel):
    """领域事件基类，所有具体领域事件均继承自此模型。

    Attributes:
        event_id: 事件唯一标识符，默认使用 UUID4。
        event_type: 事件类型字符串，用于路由和订阅匹配。
        factory_id: 工厂标识符，实现多租户隔离。
        occurred_at: 事件发生时间，默认为 UTC 当前时间。
        payload: 事件负载数据字典。
        version: 事件模式版本号。
    """
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    factory_id: str
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    payload: dict
    version: str = "1.0"
