"""common/middleware/rate_limit.py — Simple in-memory token bucket rate limiter"""
import time
import threading
from collections import defaultdict
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

DEFAULT_REQUESTS_PER_MINUTE = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory token-bucket rate limiter keyed by user_id (or IP fallback).

    Configuration:
        requests_per_minute: maximum requests allowed per minute per user.
    """

    def __init__(self, app, requests_per_minute: int = DEFAULT_REQUESTS_PER_MINUTE):
        """初始化令牌桶限流中间件。

        Args:
            app: ASGI 应用实例。
            requests_per_minute: 每分钟每用户允许的最大请求数，默认 60。
        """
        super().__init__(app)
        self.rate = requests_per_minute
        self._buckets: dict[str, tuple[int, float]] = {}  # key -> (tokens, last_refill)
        self._lock = threading.Lock()

    async def dispatch(self, request: Request, call_next):
        """处理请求，对 /api/ 路径执行令牌桶限流检查。

        Args:
            request: Starlette 请求对象。
            call_next: 下一个中间件或路由处理器的异步调用。

        Returns:
            未超限时返回下游响应，超限时返回 429 JSON 响应。
        """
        path = request.url.path.rstrip("/")
        # Skip rate limiting for non-API paths
        if not path.startswith("/api/"):
            return await call_next(request)

        user_id = getattr(request.state, "user_id", None)
        if not user_id:
            user_id = request.client.host if request.client else "unknown"

        if not self._consume(user_id):
            return JSONResponse(
                status_code=429,
                content={
                    "success": False,
                    "error": {
                        "code": "RATE_LIMITED",
                        "message": f"Rate limit exceeded ({self.rate} req/min). Try again later.",
                    },
                },
            )

        return await call_next(request)

    def _consume(self, key: str) -> bool:
        """尝试从令牌桶中消费一个令牌。

        基于经过时间自动补充令牌，实现滑动窗口限流。

        Args:
            key: 限流键（通常为用户ID或IP地址）。

        Returns:
            成功消费令牌返回 True，令牌不足返回 False。
        """
        now = time.monotonic()
        with self._lock:
            tokens, last_refill = self._buckets.get(key, (self.rate, now))
            # 根据经过时间补充令牌
            elapsed = now - last_refill
            tokens = min(self.rate, tokens + elapsed * (self.rate / 60.0))
            if tokens < 1.0:
                return False
            tokens -= 1.0
            self._buckets[key] = (tokens, now)
            return True
