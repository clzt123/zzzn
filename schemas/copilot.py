"""schemas/copilot.py — Copilot chat schemas (v1.0.0)"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field

# ── SSE Event Type Constants (versioned) ──────────────────────────
# Format: <category>.<operation>.v<major>
# Breaking changes to event shape MUST bump the major version.

SSE_EVENT_DELTA = "copilot.delta.v1"
SSE_EVENT_TOOL_CALL = "tool_call.v1"
SSE_EVENT_TOOL_RESULT = "tool_result.v1"
SSE_EVENT_DONE = "orchestrator.done.v1"
SSE_EVENT_ERROR = "orchestrator.error.v1"

# ── Request / Response ────────────────────────────────────────────


class CopilotChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: str | None = None


class CopilotChatResponse(BaseModel):
    message: str
    intent: str | None = None
    citations: list[dict] = Field(default_factory=list)
    sql_rendered: str | None = None
    cypher_rendered: str | None = None
    conversation_id: str


# ── SSE Event Payloads ─────────────────────────────────────────────


class SSEEvent(BaseModel):
    """Base SSE event — all streaming events follow this shape."""
    type: str  # one of the SSE_EVENT_* constants
    content: str = ""
    tool_name: str | None = None
    conversation_id: str | None = None
    metadata: dict = Field(default_factory=dict)
