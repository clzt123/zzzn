"""tools.base — ToolDefinition, ToolPurity, and RetryPolicy dataclasses"""

from dataclasses import dataclass, field
from typing import Callable, Literal, Any

from pydantic import BaseModel

from domain.quality.enums import UserRole

ToolPurity = Literal["readonly", "mutating", "external"]


@dataclass
class RetryPolicy:
    max_retries: int = 3
    backoff_factor: float = 2.0
    max_delay_seconds: float = 30.0


@dataclass
class ToolDefinition:
    name: str
    description: str
    category: str  # graph / rag / sql / mes / alert
    purity: ToolPurity
    func: Callable  # async callable(params: BaseModel, user_id: str, factory_id: str) -> Any
    required_roles: list[UserRole]
    parameter_schema: type[BaseModel]
    timeout_ms: int = 30000
    cache_enabled: bool = False
    cache_ttl: int = 300
    retry_policy: RetryPolicy | None = None
    idempotency_key_path: str | None = None  # for mutating tools
    tags: list[str] = field(default_factory=list)
