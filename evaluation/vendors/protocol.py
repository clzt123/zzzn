"""evaluation/vendors/protocol.py — LLMVendorAdapter Protocol (v1.0.0)

The contract that every LLM vendor adapter must fulfill.
Uses typing.Protocol for structural subtyping — no inheritance required,
but adapters SHOULD extend BaseLLMVendorAdapter for timeout/retry/circuit behavior.
"""
from __future__ import annotations

from typing import Any, AsyncIterator, Protocol, runtime_checkable

from evaluation.vendors.models import TokenUsageStats, VendorPricing


@runtime_checkable
class LLMVendorAdapter(Protocol):
    """Protocol defining the LLM vendor integration contract.

    Every vendor adapter (DeepSeek, OpenAI, Anthropic) implements this contract.
    The system routes to the correct adapter via LLMVendorRegistry, never
    via `if vendor_name == ...` branching.
    """

    @property
    def vendor_name(self) -> str:
        """Unique vendor identifier, e.g. 'deepseek', 'openai', 'anthropic'."""
        ...

    @property
    def model_name(self) -> str:
        """The specific model this adapter targets, e.g. 'deepseek-chat'."""
        ...

    # ── Core Chat Methods ────────────────────────────────────────

    async def chat(
        self, messages: list[dict[str, str]], **kwargs: Any
    ) -> str:
        """Send a chat completion request and return the response text."""
        ...

    async def chat_stream(
        self, messages: list[dict[str, str]], **kwargs: Any
    ) -> AsyncIterator[str]:
        """Send a chat completion request and stream response tokens."""
        ...

    # ── Health / Metadata ─────────────────────────────────────────

    async def health_check(self) -> bool:
        """Check if the vendor API is reachable and authenticated."""
        ...

    def get_pricing(self) -> VendorPricing:
        """Return pricing information for this vendor/model."""
        ...

    def get_token_count(self, text: str) -> int:
        """Estimate token count for a given text."""
        ...

    def parse_tool_calls(self, response: Any) -> list[dict[str, Any]]:
        """Parse tool call requests from a raw LLM response."""
        ...
