"""Copilot Application Service — transaction boundary + DTO assembly (v1.0.0)"""
from typing import AsyncIterator
from common.uow.base import UnitOfWork
from common.exceptions import BusinessException
from schemas.copilot import (
    CopilotChatRequest,
    CopilotChatResponse,
    SSE_EVENT_DELTA,
    SSE_EVENT_TOOL_CALL,
    SSE_EVENT_TOOL_RESULT,
    SSE_EVENT_DONE,
    SSE_EVENT_ERROR,
)
from orchestrators.copilot_orchestrator.orchestrator import CopilotOrchestrator
from orchestrators.copilot_orchestrator.state import CopilotState
from tools.registry import ToolExecutionContext


class CopilotApplicationService:
    def __init__(self, uow_factory, orchestrator: CopilotOrchestrator):
        self.uow_factory = uow_factory
        self.orchestrator = orchestrator

    async def chat(
        self, request: CopilotChatRequest,
        user_id: str, factory_id: str, roles: list[str]
    ) -> CopilotChatResponse:
        context = ToolExecutionContext(
            user_id=user_id, factory_id=factory_id, user_roles=roles
        )
        initial_state: CopilotState = {
            "user_message": request.message,
            "conversation_id": request.conversation_id,
            "user_roles": roles,
            "detected_intent": "",
            "query_name": None, "params": None, "agent_name": None,
            "query_result": None, "rag_results": [], "agent_result": None,
            "response_message": "", "data": None,
            "citations": [], "sources": [], "confidence": 0.0,
            "requires_clarification": False,
            "error": None, "messages": [],
        }
        async with self.uow_factory(factory_id) as uow:
            result = await self.orchestrator.run(initial_state, context)
            await uow.commit()

        conversation_id = request.conversation_id or result.get("_metadata", {}).get("run_id", "unknown")
        return CopilotChatResponse(
            message=result.get("response_message", ""),
            intent=result.get("detected_intent"),
            citations=[{"source": c} for c in result.get("citations", [])],
            sql_rendered=None,
            cypher_rendered=None,
            conversation_id=conversation_id,
        )

    async def chat_stream(
        self, request: CopilotChatRequest,
        user_id: str, factory_id: str, roles: list[str]
    ) -> AsyncIterator[dict]:
        """Stream LLM tokens and tool calls as versioned SSE events.

        Event types are versioned (e.g. copilot.delta.v1). The frontend
        SSE client parses these into typed SSEEvent objects.
        """
        context = ToolExecutionContext(
            user_id=user_id, factory_id=factory_id, user_roles=roles
        )
        initial_state: CopilotState = {
            "user_message": request.message,
            "conversation_id": request.conversation_id,
            "user_roles": roles,
            "detected_intent": "",
            "query_name": None, "params": None, "agent_name": None,
            "query_result": None, "rag_results": [], "agent_result": None,
            "response_message": "", "data": None,
            "citations": [], "sources": [], "confidence": 0.0,
            "requires_clarification": False,
            "error": None, "messages": [],
        }
        run_id = None
        async with self.uow_factory(factory_id) as uow:
            async for raw in self.orchestrator.run_stream(initial_state, context):
                event_type = raw.get("event", "")
                data = raw.get("data", {})

                # Map LangGraph stream events to versioned SSE events
                if event_type == "on_chat_model_stream":
                    chunk = data.get("chunk", {})
                    content = (
                        chunk.content
                        if hasattr(chunk, "content")
                        else chunk.get("content", "")
                    )
                    if content:
                        yield {
                            "type": SSE_EVENT_DELTA,
                            "content": content,
                        }

                elif event_type == "on_tool_start":
                    yield {
                        "type": SSE_EVENT_TOOL_CALL,
                        "tool_name": raw.get("name", "unknown"),
                    }

                elif event_type == "on_tool_end":
                    output = data.get("output", "")
                    yield {
                        "type": SSE_EVENT_TOOL_RESULT,
                        "content": str(output),
                    }

                elif event_type == "on_chain_end":
                    # Capture run_id from final node output
                    chain_output = data.get("output", {})
                    if isinstance(chain_output, dict):
                        meta = chain_output.get("_metadata", {})
                        if meta:
                            run_id = meta.get("run_id")

        # Terminal event — signals stream completion to frontend
        yield {
            "type": SSE_EVENT_DONE,
            "content": "",
            "conversation_id": run_id,
        }
