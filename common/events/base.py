"""common/events/base.py — base domain event"""
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import uuid


class DomainEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    factory_id: str
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    payload: dict
    version: str = "1.0"
