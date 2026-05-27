"""evaluation/vendors/adapters/deepseek.py — DeepSeek vendor adapter via langchain_openai"""
from __future__ import annotations

import logging
from typing import Any, AsyncIterator

from evaluation.vendors.base import BaseLLMVendorAdapter
from evaluation.vendors.models import VendorPricing

logger = logging.getLogger(__name__)


class DeepSeekVendorAdapter(BaseLLMVendorAdapter):
    """DeepSeek LLM adapter using OpenAI-compatible API.

    Models: deepseek-chat ($0.14/$0.28), deepseek-reasoner ($0.55/$2.19)
    Pricing per 1M tokens.
    """

    PRICING = {
        "deepseek-chat": VendorPricing(
            vendor_name="deepseek",
            model_name="deepseek-chat",
            input_cost_per_1m_tokens=0.14,
            output_cost_per_1m_tokens=0.28,
        ),
        "deepseek-reasoner": VendorPricing(
            vendor_name="deepseek",
            model_name="deepseek-reasoner",
            input_cost_per_1m_tokens=0.55,
            output_cost_per_1m_tokens=2.19,
        ),
    }

    def __init__(
        self,
        model_name: str = "deepseek-chat",
        *,
        api_key: str = "",
        base_url: str = "https://api.deepseek.com",
        timeout_seconds: float = 60.0,
        max_retries: int = 3,
        circuit_breaker_threshold: int = 5,
        circuit_breaker_recovery_seconds: float = 60.0,
        **kwargs: Any,
    ):
        super().__init__(
            vendor_name="deepseek",
            model_name=model_name,
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
            circuit_breaker_threshold=circuit_breaker_threshold,
            circuit_breaker_recovery_seconds=circuit_breaker_recovery_seconds,
        )
        self._api_key = api_key
        self._base_url = base_url
        self._extra_kwargs = kwargs
        self._client = None

    def _get_client(self):
        if self._client is None:
            from langchain_openai import ChatOpenAI

            self._client = ChatOpenAI(
                model=self._model_name,
                api_key=self._api_key,
                base_url=self._base_url,
                timeout=self._timeout,
                max_retries=self._max_retries,
                **self._extra_kwargs,
            )
        return self._client

    async def chat(
        self, messages: list[dict[str, str]], **kwargs: Any
    ) -> str:
        client = self._get_client()
        response = await self._call_with_resilience(
            "chat",
            client.ainvoke,
            messages,
            **kwargs,
        )
        return response.content if hasattr(response, "content") else str(response)

    async def chat_stream(
        self, messages: list[dict[str, str]], **kwargs: Any
    ) -> AsyncIterator[str]:
        client = self._get_client()
        async for chunk in client.astream(messages, **kwargs):
            if hasattr(chunk, "content") and chunk.content:
                yield chunk.content

    async def health_check(self) -> bool:
        try:
            # Lightweight check — one token generation
            await self.chat([{"role": "user", "content": "ping"}], max_tokens=1)
            return True
        except Exception as e:
            logger.warning(f"DeepSeek health check failed: {e}")
            return False

    def get_pricing(self) -> VendorPricing:
        return self.PRICING.get(
            self._model_name,
            VendorPricing(
                vendor_name="deepseek",
                model_name=self._model_name,
                input_cost_per_1m_tokens=0.0,
                output_cost_per_1m_tokens=0.0,
            ),
        )

    def get_token_count(self, text: str) -> int:
        """DeepSeek uses a tokenizer similar to GPT-4. Approximate with tiktoken."""
        try:
            import tiktoken
            enc = tiktoken.get_encoding("cl100k_base")
            return len(enc.encode(text))
        except ImportError:
            return len(text) // 4

    def parse_tool_calls(self, response: Any) -> list[dict[str, Any]]:
        if hasattr(response, "tool_calls") and response.tool_calls:
            return [
                {
                    "name": tc.get("name", ""),
                    "arguments": tc.get("args", {}),
                    "id": tc.get("id", ""),
                }
                for tc in response.tool_calls
            ]
        return []
