"""tests/unit/test_event_bus.py"""
import pytest
from unittest.mock import AsyncMock
from common.events.event_bus import EventBus
from common.events.domain_events import DefectDetectedEvent


class TestEventBus:
    @pytest.fixture
    def bus(self):
        return EventBus()

    @pytest.mark.asyncio
    async def test_publish_calls_subscribed_handler(self, bus):
        handler = AsyncMock()
        bus.subscribe("defect.detected", handler)
        event = DefectDetectedEvent(factory_id="lonhua", payload={"code": "D001"})
        await bus.publish(event)
        handler.assert_awaited_once_with(event)

    @pytest.mark.asyncio
    async def test_publish_does_not_call_unrelated_handler(self, bus):
        handler = AsyncMock()
        bus.subscribe("capa.closed", handler)
        event = DefectDetectedEvent(factory_id="lonhua", payload={"code": "D001"})
        await bus.publish(event)
        handler.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_unsubscribe_removes_handler(self, bus):
        handler = AsyncMock()
        bus.subscribe("defect.detected", handler)
        bus.unsubscribe("defect.detected", handler)
        event = DefectDetectedEvent(factory_id="lonhua", payload={})
        await bus.publish(event)
        handler.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_publish_calls_multiple_handlers(self, bus):
        h1, h2 = AsyncMock(), AsyncMock()
        bus.subscribe("defect.detected", h1)
        bus.subscribe("defect.detected", h2)
        event = DefectDetectedEvent(factory_id="lonhua", payload={})
        await bus.publish(event)
        h1.assert_awaited_once()
        h2.assert_awaited_once()

    def test_list_subscribers(self, bus):
        handler = AsyncMock()
        bus.subscribe("defect.detected", handler)
        subs = bus.list_subscribers("defect.detected")
        assert len(subs) == 1
        assert subs[0] == handler

    def test_list_subscribers_empty(self, bus):
        subs = bus.list_subscribers("nonexistent")
        assert subs == []
