"""tools.registry — ToolRegistry for registering, discovering, and executing tools"""

import time
from typing import Any

from pydantic import BaseModel

from domain.quality.enums import UserRole
from common.exceptions import AgentException, PermissionException
from tools.base import ToolDefinition, ToolPurity


class ToolExecutionContext(BaseModel):
    user_id: str
    factory_id: str
    user_roles: list[UserRole]


class ToolRegistry:
    _tools: dict[str, ToolDefinition] = {}

    @classmethod
    def register(cls, definition: ToolDefinition) -> None:
        if definition.name in cls._tools:
            raise AgentException(
                code="TOOL_DUP",
                message=f"Tool '{definition.name}' already registered",
            )
        cls._tools[definition.name] = definition

    @classmethod
    def get(cls, name: str) -> ToolDefinition:
        if name not in cls._tools:
            raise AgentException(
                code="TOOL_NOT_FOUND",
                message=f"Tool '{name}' not found",
            )
        return cls._tools[name]

    @classmethod
    def list_for_llm(
        cls, roles: list[UserRole], purity: ToolPurity | None = None
    ) -> list[dict]:
        """Return OpenAI function-calling format tool descriptors filtered by role and optional purity."""
        tools = []
        for t in cls._tools.values():
            if not any(r in t.required_roles for r in roles):
                continue
            if purity and t.purity != purity:
                continue
            tools.append(
                {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameter_schema.model_json_schema(),
                }
            )
        return tools

    @classmethod
    def list_readonly(cls, roles: list[UserRole]) -> list[dict]:
        return cls.list_for_llm(roles, purity="readonly")

    @classmethod
    async def execute(
        cls, tool_name: str, params: dict, context: ToolExecutionContext
    ) -> Any:
        tool = cls.get(tool_name)
        cls._check_permission(tool, context.user_roles)
        validated = tool.parameter_schema(**params)
        _start = time.perf_counter()
        result = await tool.func(
            validated, user_id=context.user_id, factory_id=context.factory_id
        )
        return result

    @classmethod
    def _check_permission(cls, tool: ToolDefinition, roles: list[UserRole]) -> None:
        if not any(r in tool.required_roles for r in roles):
            raise PermissionException(
                code="TOOL_DENIED",
                message=f"Tool '{tool.name}' requires one of: {[r.value for r in tool.required_roles]}",
            )

    @classmethod
    def clear(cls) -> None:
        """For testing only — clear all registered tools."""
        cls._tools.clear()

    @classmethod
    def count(cls) -> int:
        return len(cls._tools)
