"""common/events/event_bus.py — 进程内事件总线，支持可选的 Redis 后端。

提供基于发布-订阅模式的事件总线，支持进程内事件分发和通过 Redis Pub/Sub 的跨进程广播。
"""

from __future__ import annotations
from collections import defaultdict
from typing import Callable, Awaitable, TYPE_CHECKING
from common.events.base import DomainEvent

if TYPE_CHECKING:
    from redis.asyncio import Redis

EventHandler = Callable[[DomainEvent], Awaitable[None]]


class EventBus:
    """进程内事件总线，支持基于 Redis 的跨进程事件广播。

    Attributes:
        _handlers: 事件类型到处理器列表的映射字典。
        _redis: 可选的 Redis 客户端，用于跨进程事件广播。
    """

    def __init__(self, redis_client: Redis | None = None):
        """初始化事件总线。

        Args:
            redis_client: 可选的 Redis 异步客户端，提供后跨进程事件通过 Redis Pub/Sub 广播。
        """
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._redis = redis_client

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """订阅指定事件类型。

        Args:
            event_type: 事件类型字符串。
            handler: 事件处理器异步回调函数。
        """
        self._handlers[event_type].append(handler)

    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        """取消订阅指定事件类型。

        Args:
            event_type: 事件类型字符串。
            handler: 要移除的事件处理器回调函数。
        """
        if event_type in self._handlers:
            self._handlers[event_type].remove(handler)

    async def publish(self, event: DomainEvent) -> None:
        """发布事件，通知所有订阅的处理器并可选地通过 Redis 广播。

        Args:
            event: 要发布的领域事件实例。
        """
        for handler in self._handlers.get(event.event_type, []):
            await handler(event)
        if self._redis:
            channel = f"events:{event.factory_id}:{event.event_type}"
            await self._redis.publish(channel, event.model_dump_json())

    def list_subscribers(self, event_type: str) -> list[EventHandler]:
        """列出指定事件类型的已注册处理器。

        Args:
            event_type: 事件类型字符串。

        Returns:
            已注册的事件处理器列表。
        """
        return list(self._handlers.get(event_type, []))
