"""services/llm_service.py — LLM service wrapping DeepSeek API via LangChain"""
from typing import AsyncIterator
from langchain_openai import ChatOpenAI
from configs.settings import settings


class LLMService:
    """LLM服务，封装通过 LangChain 调用 DeepSeek API 的功能。

    支持多种模型的懒加载客户端缓存，提供同步聊天和流式聊天两种调用方式。

    Attributes:
        _clients: 模型名称到 ChatOpenAI 客户端的缓存字典。
    """

    def __init__(self):
        """初始化 LLM 服务。"""
        self._clients: dict[str, ChatOpenAI] = {}

    def _get_client(self, model_name: str) -> ChatOpenAI:
        """获取或创建指定模型的 ChatOpenAI 客户端（懒加载，带缓存）。

        Args:
            model_name: 模型名称，如 "deepseek-chat"、"deepseek-reasoner"。

        Returns:
            ChatOpenAI: 配置好的 LangChain ChatOpenAI 客户端实例。
        """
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
        """同步（非流式）聊天，等待完整回复后返回。

        Args:
            model: 模型名称。
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}, ...]。
            **kwargs: 传递给 LangChain ainvoke 的额外参数。

        Returns:
            str: LLM 返回的完整文本内容。
        """
        client = self._get_client(model)
        response = await client.ainvoke(messages, **kwargs)
        return response.content

    async def chat_stream(self, model: str, messages: list[dict], **kwargs) -> AsyncIterator[str]:
        """流式聊天，逐块返回 LLM 生成的内容。

        Args:
            model: 模型名称。
            messages: 消息列表。
            **kwargs: 传递给 LangChain astream 的额外参数。

        Yields:
            str: LLM 生成的文本片段（chunk）。
        """
        client = self._get_client(model)
        async for chunk in client.astream(messages, **kwargs):
            if chunk.content:
                yield chunk.content
