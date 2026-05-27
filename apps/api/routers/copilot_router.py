"""Copilot API Router — thin request/response layer with SSE streaming"""
import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from schemas.copilot import CopilotChatRequest, CopilotChatResponse
from apps.api.dependencies import (
    get_current_user,
    get_copilot_app_service,
)

router = APIRouter()


@router.post("/chat", response_model=CopilotChatResponse)
async def chat(
    request: CopilotChatRequest,
    user: dict = Depends(get_current_user),
):
    """Chat with the Quality AI Copilot (synchronous).

    Returns a complete response after processing.
    """
    service = get_copilot_app_service()
    return await service.chat(
        request,
        user_id=user["user_id"],
        factory_id=user["factory_id"],
        roles=[user["role"]],
    )


@router.post("/chat/stream")
async def chat_stream(
    request: CopilotChatRequest,
    user: dict = Depends(get_current_user),
):
    """Chat with the Quality AI Copilot (streaming via Server-Sent Events).

    Returns a text/event-stream that pushes tokens as they are generated.
    """
    service = get_copilot_app_service()

    async def event_generator():
        try:
            async for event in service.chat_stream(
                request,
                user_id=user["user_id"],
                factory_id=user["factory_id"],
                roles=[user["role"]],
            ):
                yield f"data: {json.dumps(event)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
