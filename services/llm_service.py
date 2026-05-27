"""services/llm_service.py — LLM service wrapping DeepSeek API via LangChain"""
from typing import AsyncIterator
from langchain_openai import ChatOpenAI
from configs.settings import settings


class LLMService:
    def __init__(self):
        self._clients: dict[str, ChatOpenAI] = {}

    def _get_client(self, model_name: str) -> ChatOpenAI:
        if model_name not in self._clients:
            self._clients[model_name] = ChatOpenAI(
                model=model_name,
                api_key=settings.model.DEEPSEEK_API_KEY,
                base_url=settings.model.DEEPSEEK_BASE_URL,
                temperature=0.1,
                max_tokens=4000,
                timeout=settings.model.LLM_TIMEOUT_SECONDS,
                max_retries=2,
            )
        return self._clients[model_name]

    async def chat(self, model: str, messages: list[dict], **kwargs) -> str:
        client = self._get_client(model)
        response = await client.ainvoke(messages, **kwargs)
        return response.content

    async def chat_stream(self, model: str, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        client = self._get_client(model)
        async for chunk in client.astream(messages, **kwargs):
            if chunk.content:
                yield chunk.content
