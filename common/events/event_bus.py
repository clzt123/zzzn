"""common/events/event_bus.py — in-process event bus with optional Redis backend"""
from __future__ import annotations
from collections import defaultdict
from typing import Callable, Awaitable, TYPE_CHECKING
from common.events.base import DomainEvent

if TYPE_CHECKING:
    from redis.asyncio import Redis

EventHandler = Callable[[DomainEvent], Awaitable[None]]


class EventBus:
    def __init__(self, redis_client: Redis | None = None):
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._redis = redis_client

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        self._handlers[event_type].append(handler)

    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        if event_type in self._handlers:
            self._handlers[event_type].remove(handler)

    async def publish(self, event: DomainEvent) -> None:
        for handler in self._handlers.get(event.event_type, []):
            await handler(event)
        if self._redis:
            channel = f"events:{event.factory_id}:{event.event_type}"
            await self._redis.publish(channel, event.model_dump_json())

    def list_subscribers(self, event_type: str) -> list[EventHandler]:
        return list(self._handlers.get(event_type, []))
