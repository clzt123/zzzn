"""common/middleware/audit.py — Request audit logging middleware"""
import logging
import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = logging.getLogger("audit")


class AuditMiddleware(BaseHTTPMiddleware):
    """Logs method, path, status_code, user_id, factory_id, and latency_ms for every request."""

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        user_id = getattr(request.state, "user_id", "anonymous")
        factory_id = getattr(request.state, "factory_id", "unknown")

        logger.info(
            "AUDIT",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "user_id": user_id,
                "factory_id": factory_id,
                "latency_ms": latency_ms,
            },
        )

        return response
