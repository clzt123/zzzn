"""工具基础定义模块。

定义工具的核心数据类：ToolDefinition（工具定义）、ToolPurity（纯净度等级）、
RetryPolicy（重试策略）。
"""

from dataclasses import dataclass, field
from typing import Callable, Literal, Any

from pydantic import BaseModel

from domain.quality.enums import UserRole

ToolPurity = Literal["readonly", "mutating", "external"]


@dataclass
class RetryPolicy:
    """工具调用重试策略。

    Attributes:
        max_retries: 最大重试次数，默认 3。
        backoff_factor: 退避因子，默认 2.0（指数退避）。
        max_delay_seconds: 最大延迟秒数，默认 30.0。
    """
    max_retries: int = 3
    backoff_factor: float = 2.0
    max_delay_seconds: float = 30.0


@dataclass
class ToolDefinition:
    """工具定义数据类。

    描述一个可注册到 ToolRegistry 的工具的完整元数据。

    Attributes:
        name: 工具唯一名称（如 "rag.sop_search"）。
        description: 工具描述，供 LLM 理解工具用途。
        category: 工具类别（graph / rag / sql / mes / alert）。
        purity: 工具纯净度（readonly / mutating / external）。
        func: 异步可调用函数，签名为 (params: BaseModel, user_id: str, factory_id: str) -> Any。
        required_roles: 调用此工具所需的用户角色列表。
        parameter_schema: 参数 Pydantic 模型类。
        timeout_ms: 工具执行超时时间（毫秒），默认 30000。
        cache_enabled: 是否启用缓存，默认 False。
        cache_ttl: 缓存 TTL（秒），默认 300。
        retry_policy: 重试策略（可选）。
        idempotency_key_path: 幂等键路径，用于可变工具（可选）。
        tags: 工具标签列表。
    """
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
