"""common/middleware/tracing.py — Request ID propagation and timing middleware"""
import logging
import time
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = logging.getLogger(__name__)

TRACE_HEADER = "X-Trace-Id"


class TracingMiddleware(BaseHTTPMiddleware):
    """Generates or propagates X-Trace-Id header and records request timing.

    Must be the OUTERMOST middleware so it captures the full request lifecycle
    including time spent in auth, audit, and downstream middleware.
    """

    async def dispatch(self, request: Request, call_next):
        trace_id = request.headers.get(TRACE_HEADER, str(uuid.uuid4()))
        request.state.trace_id = trace_id
        request.state.start_time = time.perf_counter()

        response = await call_next(request)

        response.headers[TRACE_HEADER] = trace_id

        elapsed_ms = round(
            (time.perf_counter() - request.state.start_time) * 1000, 2
        )
        logger.debug(
            "Request trace_id=%s method=%s path=%s status=%s elapsed_ms=%s",
            trace_id, request.method, request.url.path,
            response.status_code, elapsed_ms,
        )

        return response
