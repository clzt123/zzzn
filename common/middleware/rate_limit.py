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
        super().__init__(app)
        self.rate = requests_per_minute
        self._buckets: dict[str, tuple[int, float]] = {}  # key -> (tokens, last_refill)
        self._lock = threading.Lock()

    async def dispatch(self, request: Request, call_next):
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
        now = time.monotonic()
        with self._lock:
            tokens, last_refill = self._buckets.get(key, (self.rate, now))
            # Refill tokens based on elapsed time
            elapsed = now - last_refill
            tokens = min(self.rate, tokens + elapsed * (self.rate / 60.0))
            if tokens < 1.0:
                return False
            tokens -= 1.0
            self._buckets[key] = (tokens, now)
            return True
