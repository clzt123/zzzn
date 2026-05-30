"""schemas/copilot.py — AI Copilot 聊天交互数据模型 (v1.0.0)

本模块定义 AI Copilot 对话功能的数据模型，包括:
    - 请求/响应模型: CopilotChatRequest、CopilotChatResponse
    - SSE 事件模型: SSEEvent，用于服务端推送流式响应
    - SSE 事件类型常量: 定义标准化的 SSE 事件类型标识符

SSE (Server-Sent Events) 事件类型命名规范:
    格式为 <category>.<operation>.v<major>，
    破坏性变更必须升级主版本号 (major version)。
"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field

# ── SSE 事件类型常量（版本化）───────────────────────────────────
# 格式: <category>.<operation>.v<major>
# 事件结构的破坏性变更必须升级主版本号。

SSE_EVENT_DELTA = "copilot.delta.v1"
SSE_EVENT_TOOL_CALL = "tool_call.v1"
SSE_EVENT_TOOL_RESULT = "tool_result.v1"
SSE_EVENT_DONE = "orchestrator.done.v1"
SSE_EVENT_ERROR = "orchestrator.error.v1"

# ── Request / Response ────────────────────────────────────────────


class CopilotChatRequest(BaseModel):
    """Copilot 聊天请求模型。

    用户向 AI Copilot 发送消息的请求体，支持多轮对话。

    属性:
        message: 用户消息内容，长度 1-4000 字符。
        conversation_id: 会话ID，可选。传入已有会话ID可继续多轮对话，
                         不传则创建新会话。

    验证规则:
        - message 长度必须在 1-4000 字符之间
    """
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: str | None = None


class CopilotChatResponse(BaseModel):
    """Copilot 聊天响应模型。

    AI Copilot 对用户消息的完整（非流式）响应。

    属性:
        message: AI 生成的回复消息文本。
        intent: 识别出的用户意图类别，如 "rca"、"trace"、"risk" 等，可能为 None。
        citations: 回复中引用的知识来源列表，每项为包含来源信息的字典。
        sql_rendered: 渲染生成的 SQL 查询语句（当需要数据库查询时），可能为 None。
        cypher_rendered: 渲染生成的 Cypher 查询语句（当需要图数据库查询时），可能为 None。
        conversation_id: 当前会话的唯一标识符，用于多轮对话上下文关联。
    """
    message: str
    intent: str | None = None
    citations: list[dict] = Field(default_factory=list)
    sql_rendered: str | None = None
    cypher_rendered: str | None = None
    conversation_id: str


# ── SSE Event Payloads ─────────────────────────────────────────────


class SSEEvent(BaseModel):
    """SSE (Server-Sent Events) 基础事件模型。

    所有流式 SSE 推送事件均遵循此结构。用于 Copilot 对话的实时流式响应，
    支持文本增量 (delta)、工具调用、工具结果、完成和错误等事件类型。

    属性:
        type: 事件类型，取值为 SSE_EVENT_* 常量之一。
        content: 事件内容，默认为空字符串。
        tool_name: 工具名称，仅在工具调用/结果事件中使用，可选。
        conversation_id: 关联的会话ID，可选。
        metadata: 附加元数据字典，默认空字典。
    """
    type: str  # one of the SSE_EVENT_* constants
    content: str = ""
    tool_name: str | None = None
    conversation_id: str | None = None
    metadata: dict = Field(default_factory=dict)
