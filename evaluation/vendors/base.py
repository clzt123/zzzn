"""evaluation/vendors/base.py — BaseLLMVendorAdapter with timeout/retry/circuit breaker (v1.0.0)

Provides infrastructure behavior that all vendor adapters inherit:
- Configurable timeout per request
- Exponential backoff retry with jitter
- Circuit breaker state machine
- Vendor name / model name identity
"""
from __future__ import annotations

import asyncio
import logging
import random
import time
from abc import ABC, abstractmethod
from typing import Any, AsyncIterator, Callable

logger = logging.getLogger(__name__)


class VendorAdapterError(Exception):
    """Base exception for vendor adapter failures."""


class VendorTimeoutError(VendorAdapterError):
    """Raised when a vendor API call times out."""


class VendorConnectionError(VendorAdapterError):
    """Raised when a vendor API connection fails."""


class VendorCircuitBreakerOpenError(VendorAdapterError):
    """Raised when the circuit breaker is open for a vendor."""


class BaseLLMVendorAdapter(ABC):
    """Base class for LLM vendor adapters with resilience patterns.

    Subclasses implement the LLMVendorAdapter Protocol methods.
    This base provides:
    - _call_with_resilience() wrapper for every API call
    - Circuit breaker: closed → open (after N failures) → half_open → closed
    - Retry with exponential backoff + jitter
    - Timeout enforcement
    """

    def __init__(
        self,
        vendor_name: str,
        model_name: str,
        *,
        timeout_seconds: float = 60.0,
        max_retries: int = 3,
        circuit_breaker_threshold: int = 5,
        circuit_breaker_recovery_seconds: float = 60.0,
    ):
        self._vendor_name = vendor_name
        self._model_name = model_name
        self._timeout = timeout_seconds
        self._max_retries = max_retries
        self._cb_threshold = circuit_breaker_threshold
        self._cb_recovery = circuit_breaker_recovery_seconds

        self._failure_count = 0
        self._last_failure_time: float = 0.0
        self._circuit_open = False

    @property
    def vendor_name(self) -> str:
        return self._vendor_name

    @property
    def model_name(self) -> str:
        return self._model_name

    # ── Abstract Methods (subclasses must implement) ──────────────

    @abstractmethod
    async def chat(
        self, messages: list[dict[str, str]], **kwargs: Any
    ) -> str:
        """Send a chat completion request and return the response text."""

    @abstractmethod
    async def chat_stream(
        self, messages: list[dict[str, str]], **kwargs: Any
    ) -> AsyncIterator[str]:
        """Send a chat completion request and stream response tokens."""

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the vendor API is reachable and authenticated."""

    @abstractmethod
    def get_pricing(self) -> Any:
        """Return pricing information for this vendor/model."""

    @abstractmethod
    def get_token_count(self, text: str) -> int:
        """Estimate token count for a given text."""

    @abstractmethod
    def parse_tool_calls(self, response: Any) -> list[dict[str, Any]]:
        """Parse tool call requests from a raw LLM response."""

    # ── Resilience Infrastructure ─────────────────────────────────

    async def _call_with_resilience(
        self,
        operation: str,
        func: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """Execute a vendor call with timeout, retry, and circuit breaker.

        Args:
            operation: Human-readable operation name for logging.
            func: Async callable to execute.
            *args, **kwargs: Passed to func.

        Returns:
            The return value of func.

        Raises:
            VendorCircuitBreakerOpenError: If circuit is open.
            VendorAdapterError: On all failures after retries exhausted.
        """
        self._check_circuit_breaker(operation)

        last_exception: Exception | None = None

        for attempt in range(1, self._max_retries + 2):
            try:
                logger.debug(
                    "[%s][%s] %s attempt=%d",
                    self._vendor_name,
                    self._model_name,
                    operation,
                    attempt,
                )
                result = await asyncio.wait_for(
                    func(*args, **kwargs), timeout=self._timeout
                )
                self._on_success()
                return result

            except asyncio.TimeoutError:
                last_exception = VendorTimeoutError(
                    f"{operation} timed out after {self._timeout}s"
                )

            except VendorAdapterError as exc:
                last_exception = exc
            except Exception as exc:
                last_exception = VendorConnectionError(
                    f"{operation} failed: {exc}"
                )

            if attempt <= self._max_retries:
                delay = self._backoff_delay(attempt)
                logger.warning(
                    "[%s][%s] %s attempt=%d failed: %s — retrying in %.1fs",
                    self._vendor_name,
                    self._model_name,
                    operation,
                    attempt,
                    last_exception,
                    delay,
                )
                await asyncio.sleep(delay)

        self._on_failure()
        raise last_exception  # type: ignore[misc]

    def _backoff_delay(self, attempt: int) -> float:
        """Exponential backoff with jitter: base * 2^attempt + random."""
        base = 1.0
        delay = base * (2 ** attempt)
        jitter = random.uniform(0, delay * 0.3)
        return min(delay + jitter, 30.0)

    # ── Circuit Breaker ───────────────────────────────────────────

    def _check_circuit_breaker(self, operation: str) -> None:
        if not self._circuit_open:
            return

        elapsed = time.monotonic() - self._last_failure_time
        if elapsed >= self._cb_recovery:
            self._circuit_open = False
            logger.info(
                "[%s][%s] Circuit breaker half-open — probing",
                self._vendor_name,
                self._model_name,
            )
        else:
            raise VendorCircuitBreakerOpenError(
                f"Circuit open for {operation} — "
                f"retry in {self._cb_recovery - elapsed:.0f}s"
            )

    def _on_success(self) -> None:
        self._failure_count = 0
        self._circuit_open = False

    def _on_failure(self) -> None:
        self._failure_count += 1
        self._last_failure_time = time.monotonic()
        if self._failure_count >= self._cb_threshold:
            self._circuit_open = True
            logger.error(
                "[%s][%s] Circuit breaker OPEN — %d consecutive failures",
                self._vendor_name,
                self._model_name,
                self._failure_count,
            )
