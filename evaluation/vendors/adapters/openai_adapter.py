"""evaluation/vendors/adapters/openai_adapter.py — OpenAI vendor adapter via langchain_openai"""
from __future__ import annotations

import logging
from typing import Any, AsyncIterator

from evaluation.vendors.base import BaseLLMVendorAdapter
from evaluation.vendors.models import VendorPricing

logger = logging.getLogger(__name__)


class OpenAIVendorAdapter(BaseLLMVendorAdapter):
    """OpenAI LLM adapter using langchain_openai.

    Models: gpt-4o ($2.50/$10.00), gpt-4o-mini ($0.15/$0.60)
    Pricing per 1M tokens.
    """

    PRICING = {
        "gpt-4o": VendorPricing(
            vendor_name="openai",
            model_name="gpt-4o",
            input_cost_per_1m_tokens=2.50,
            output_cost_per_1m_tokens=10.00,
        ),
        "gpt-4o-mini": VendorPricing(
            vendor_name="openai",
            model_name="gpt-4o-mini",
            input_cost_per_1m_tokens=0.15,
            output_cost_per_1m_tokens=0.60,
        ),
    }

    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        *,
        api_key: str = "",
        timeout_seconds: float = 60.0,
        max_retries: int = 3,
        circuit_breaker_threshold: int = 5,
        circuit_breaker_recovery_seconds: float = 60.0,
        **kwargs: Any,
    ):
        super().__init__(
            vendor_name="openai",
            model_name=model_name,
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
            circuit_breaker_threshold=circuit_breaker_threshold,
            circuit_breaker_recovery_seconds=circuit_breaker_recovery_seconds,
        )
        self._api_key = api_key
        self._extra_kwargs = kwargs
        self._client = None

    def _get_client(self):
        if self._client is None:
            from langchain_openai import ChatOpenAI

            self._client = ChatOpenAI(
                model=self._model_name,
                api_key=self._api_key,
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
            await self.chat([{"role": "user", "content": "ping"}], max_tokens=1)
            return True
        except Exception as e:
            logger.warning(f"OpenAI health check failed: {e}")
            return False

    def get_pricing(self) -> VendorPricing:
        return self.PRICING.get(
            self._model_name,
            VendorPricing(
                vendor_name="openai",
                model_name=self._model_name,
                input_cost_per_1m_tokens=0.0,
                output_cost_per_1m_tokens=0.0,
            ),
        )

    def get_token_count(self, text: str) -> int:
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
