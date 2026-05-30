"""common/middleware/auth.py — JWT verification middleware"""
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from jose import jwt, JWTError
from configs.settings import settings

logger = logging.getLogger(__name__)

PUBLIC_PATHS = {
    "/health",
    "/api/v1/auth/login",
    "/docs",
    "/openapi.json",
    "/redoc",
}


class AuthMiddleware(BaseHTTPMiddleware):
    """Verifies JWT Bearer tokens on protected routes.

    Sets request.state.user_id, request.state.username, request.state.user_role,
    and request.state.factory_id for downstream consumers.
    """

    async def dispatch(self, request: Request, call_next):
        """处理请求，对受保护路径执行 JWT Bearer 令牌验证。

        Args:
            request: Starlette 请求对象。
            call_next: 下一个中间件或路由处理器的异步调用。

        Returns:
            认证成功时返回下游响应，失败时返回 401 JSON 响应。
        """
        # 跳过公共路径的认证
        path = request.url.path.rstrip("/")
        if path in PUBLIC_PATHS or path.startswith("/docs") or path.startswith("/redoc"):
            return await call_next(request)

        authorization = request.headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            logger.warning("Missing Bearer token for path=%s", path)
            return JSONResponse(
                status_code=401,
                content={
                    "success": False,
                    "error": {"code": "NO_TOKEN", "message": "Missing Bearer token"},
                },
            )

        token = authorization.split(" ", 1)[1]
        try:
            payload = jwt.decode(
                token,
                settings.jwt.SECRET_KEY,
                algorithms=[settings.jwt.ALGORITHM],
            )
        except JWTError:
            logger.warning("Invalid or expired token for path=%s", path)
            return JSONResponse(
                status_code=401,
                content={
                    "success": False,
                    "error": {"code": "INVALID_TOKEN", "message": "Token invalid or expired"},
                },
            )

        request.state.user_id = payload.get("sub", "unknown")
        request.state.username = payload.get("username", "unknown")
        request.state.user_role = payload.get("role", "viewer")
        request.state.factory_id = payload.get("factory_id", request.headers.get("X-Factory-Id", "lonhua"))

        return await call_next(request)
