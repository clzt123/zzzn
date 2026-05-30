"""common/middleware/factory.py — Factory ID extraction and validation middleware"""
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from configs.settings import settings

logger = logging.getLogger(__name__)

PUBLIC_PATHS = {
    "/health",
    "/docs",
    "/openapi.json",
    "/redoc",
    "/api/v1/auth/login",
}


class FactoryMiddleware(BaseHTTPMiddleware):
    """Extracts and validates the X-Factory-Id header.

    Sets request.state.factory_id for downstream consumers.
    Uses the default factory_id from settings if the header is not present.
    """

    async def dispatch(self, request: Request, call_next):
        """处理请求，提取并验证 X-Factory-Id 请求头。

        Args:
            request: Starlette 请求对象。
            call_next: 下一个中间件或路由处理器的异步调用。

        Returns:
            工厂ID有效时返回下游响应，无效时返回 400 JSON 响应。
        """
        path = request.url.path.rstrip("/")
        if path in PUBLIC_PATHS or path.startswith("/docs") or path.startswith("/redoc"):
            return await call_next(request)

        factory_id = request.headers.get(
            "X-Factory-Id", settings.tenant.DEFAULT_FACTORY_ID
        )

        if factory_id not in settings.tenant.FACTORY_IDS:
            logger.warning("Unknown factory_id=%s for path=%s", factory_id, path)
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": {
                        "code": "INVALID_FACTORY",
                        "message": f"Unknown factory: {factory_id}. Valid: {settings.tenant.FACTORY_IDS}",
                    },
                },
            )

        request.state.factory_id = factory_id
        return await call_next(request)
