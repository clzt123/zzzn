"""工具注册表模块。

提供 ToolRegistry 类，用于注册、发现和执行工具。
支持按角色和纯净度过滤，以及权限检查。
"""

import time
from typing import Any

from pydantic import BaseModel

from domain.quality.enums import UserRole
from common.exceptions import AgentException, PermissionException
from tools.base import ToolDefinition, ToolPurity


class ToolExecutionContext(BaseModel):
    """工具执行上下文。

    Attributes:
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        user_roles: 用户角色列表。
    """
    user_id: str
    factory_id: str
    user_roles: list[UserRole]


class ToolRegistry:
    """工具注册表，管理所有已注册工具的注册、发现和执行。

    使用类级别的字典存储工具定义，支持按角色和纯净度过滤查询。

    Attributes:
        _tools: 工具名称到 ToolDefinition 的映射字典。
    """
    _tools: dict[str, ToolDefinition] = {}

    @classmethod
    def register(cls, definition: ToolDefinition) -> None:
        """注册一个工具定义。

        Args:
            definition: 要注册的 ToolDefinition 实例。

        Raises:
            AgentException: 如果工具名称已存在（TOOL_DUP）。
        """
        if definition.name in cls._tools:
            raise AgentException(
                code="TOOL_DUP",
                message=f"Tool '{definition.name}' already registered",
            )
        cls._tools[definition.name] = definition

    @classmethod
    def get(cls, name: str) -> ToolDefinition:
        """按名称获取工具定义。

        Args:
            name: 工具名称。

        Returns:
            对应的 ToolDefinition 实例。

        Raises:
            AgentException: 如果工具不存在（TOOL_NOT_FOUND）。
        """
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
        """返回 OpenAI function-calling 格式的工具描述列表，按角色和可选纯净度过滤。

        Args:
            roles: 用户角色列表。
            purity: 可选的纯净度过滤条件。

        Returns:
            包含 name、description、parameters 的字典列表。
        """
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
        """返回只读工具列表。

        Args:
            roles: 用户角色列表。

        Returns:
            只读工具的 function-calling 格式描述列表。
        """
        return cls.list_for_llm(roles, purity="readonly")

    @classmethod
    async def execute(
        cls, tool_name: str, params: dict, context: ToolExecutionContext
    ) -> Any:
        """执行指定的工具。

        执行过程包括：权限检查、参数校验和工具函数调用。

        Args:
            tool_name: 工具名称。
            params: 工具参数字典。
            context: 工具执行上下文。

        Returns:
            工具函数的返回值。

        Raises:
            PermissionException: 如果用户角色无权限（TOOL_DENIED）。
        """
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
        """检查用户角色是否有权限执行指定工具。

        Args:
            tool: 工具定义。
            roles: 用户角色列表。

        Raises:
            PermissionException: 如果用户角色不满足工具所需角色。
        """
        if not any(r in tool.required_roles for r in roles):
            raise PermissionException(
                code="TOOL_DENIED",
                message=f"Tool '{tool.name}' requires one of: {[r.value for r in tool.required_roles]}",
            )

    @classmethod
    def clear(cls) -> None:
        """清除所有已注册的工具（仅供测试使用）。"""
        cls._tools.clear()

    @classmethod
    def count(cls) -> int:
        """返回已注册的工具数量。

        Returns:
            已注册工具数量。
        """
        return len(cls._tools)
