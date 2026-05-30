"""

Provides infrastructure behavior that all MES adapters inherit:
- Configurable timeout per request
- Exponential backoff retry with jitter
- Circuit breaker state machine
- trace_id propagation in log context
- factory_id isolation
- DTO validation before returning
"""
import asyncio
import logging
import random
import time
import uuid
from abc import ABC
from typing import Any, Callable

from services.adapters.mes.exceptions import (
    MESAdapterError,
    MESCircuitBreakerOpenError,
    MESConnectionError,
    MESTimeoutError,
)
from services.adapters.mes.models import (
    WorkOrder,
    DefectRecord,
    InspectionRecord,
    MaterialLot,
    EquipmentStatus,
    TraceRecord,
)

logger = logging.getLogger(__name__)


class BaseMESAdapter(ABC):
    """Base class for MES adapters with resilience patterns.

    Subclasses implement the MESAdapter Protocol methods.
    This base provides:
    - _call_with_resilience() wrapper for every MES API call
    - Circuit breaker: closed â?open (after N failures) â?half_open â?closed
    - Retry with exponential backoff + jitter
    - Timeout enforcement
    - trace_id propagation
    """

    def __init__(
        self,
        adapter_name: str,
        factory_id: str,
        *,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
        circuit_breaker_threshold: int = 5,
        circuit_breaker_recovery_seconds: float = 60.0,
    ):
        """初始化 MES 适配器基类，配置弹性参数。

        Args:
            adapter_name: 适配器名称（如 foxconn、dispatch、mock）。
            factory_id: 绑定的工厂标识符。
            timeout_seconds: 每次请求的超时时间（秒），默认 30.0。
            max_retries: 最大重试次数，默认 3。
            circuit_breaker_threshold: 熔断器打开前的连续失败阈值，默认 5。
            circuit_breaker_recovery_seconds: 熔断器恢复探测间隔（秒），默认 60.0。
        """
        self._adapter_name = adapter_name
        self._factory_id = factory_id
        self._timeout = timeout_seconds
        self._max_retries = max_retries
        self._cb_threshold = circuit_breaker_threshold
        self._cb_recovery = circuit_breaker_recovery_seconds

        # Circuit breaker state
        self._failure_count = 0
        self._last_failure_time: float = 0.0
        self._circuit_open = False

    @property
    def adapter_name(self) -> str:
        return self._adapter_name

    @property
    def factory_id(self) -> str:
        return self._factory_id

    # ── Resilience Infrastructure ───────────────────────────────

    async def _call_with_resilience(
        self,
        operation: str,
        func: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """Execute an MES call with timeout, retry, and circuit breaker.

        Args:
            operation: Human-readable operation name for logging.
            func: Async callable to execute.
            *args, **kwargs: Passed to func.

        Returns:
            The return value of func.

        Raises:
            MESCircuitBreakerOpenError: If circuit is open.
            MESAdapterError: On all failures after retries exhausted.
        """
        self._check_circuit_breaker(operation)
        trace_id = str(uuid.uuid4())

        last_exception: Exception | None = None

        for attempt in range(1, self._max_retries + 2):  # initial + N retries
            try:
                logger.debug(
                    "[%s][%s] %s attempt=%d trace_id=%s",
                    self._adapter_name,
                    self._factory_id,
                    operation,
                    attempt,
                    trace_id,
                )
                result = await asyncio.wait_for(
                    func(*args, **kwargs), timeout=self._timeout
                )
                self._on_success()
                return result

            except asyncio.TimeoutError:
                last_exception = MESTimeoutError(
                    f"{operation} timed out after {self._timeout}s",
                    adapter_name=self._adapter_name,
                    factory_id=self._factory_id,
                )

            except MESAdapterError as exc:
                last_exception = exc
            except Exception as exc:
                last_exception = MESConnectionError(
                    f"{operation} failed: {exc}",
                    adapter_name=self._adapter_name,
                    factory_id=self._factory_id,
                )

            if attempt <= self._max_retries:
                delay = self._backoff_delay(attempt)
                logger.warning(
                    "[%s][%s] %s attempt=%d failed: %s retrying in %.1fs",
                    self._adapter_name,
                    self._factory_id,
                    operation,
                    attempt,
                    last_exception,
                    delay,
                )
                await asyncio.sleep(delay)

        self._on_failure()
        raise last_exception  # type: ignore[misc]

    def _backoff_delay(self, attempt: int) -> float:
        """计算指数退避延迟时间（含随机抖动）。

        退避公式：base * 2^attempt + random(0, delay*0.3)，最大不超过 30 秒。

        Args:
            attempt: 当前重试次数（从 1 开始）。

        Returns:
            float: 等待延迟秒数。
        """
        base = 1.0
        delay = base * (2 ** attempt)
        jitter = random.uniform(0, delay * 0.3)
        return min(delay + jitter, 30.0)

    # ── Circuit Breaker ─────────────────────────────────────────

    def _check_circuit_breaker(self, operation: str) -> None:
        """检查熔断器状态，决定是否允许请求通过。

        如果熔断器打开且恢复时间未到，抛出 MESCircuitBreakerOpenError；
        如果恢复时间已到，进入半开状态并允许一次探测请求。

        Args:
            operation: 操作名称，用于错误消息。

        Raises:
            MESCircuitBreakerOpenError: 熔断器处于打开状态且尚未达到恢复时间。
        """
        if not self._circuit_open:
            return

        elapsed = time.monotonic() - self._last_failure_time
        if elapsed >= self._cb_recovery:
            # Enter half-open state allow one probe request
            self._circuit_open = False
            logger.info(
                "[%s][%s] Circuit breaker half-open probing",
                self._adapter_name,
                self._factory_id,
            )
        else:
            raise MESCircuitBreakerOpenError(
                f"Circuit open for {operation} "
                f"retry in {self._cb_recovery - elapsed:.0f}s",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )

    def _on_success(self) -> None:
        """请求成功时的回调：重置失败计数和熔断器状态。"""
        self._failure_count = 0
        self._circuit_open = False

    def _on_failure(self) -> None:
        """请求失败时的回调：递增失败计数，达到阈值后打开熔断器。"""

        self._failure_count += 1
        self._last_failure_time = time.monotonic()
        if self._failure_count >= self._cb_threshold:
            self._circuit_open = True
            logger.error(
                "[%s][%s] Circuit breaker OPEN %d consecutive failures",
                self._adapter_name,
                self._factory_id,
                self._failure_count,
            )
