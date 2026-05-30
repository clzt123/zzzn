"""FastAPI 应用工厂"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from configs.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期 — 设置和清理。"""
    # 启动时设置
    try:
        from tools import register_all_tools
        register_all_tools()
    except Exception:
        pass  # 工具可能已从测试 fixture 注册
    yield
    # 关闭时清理


def create_app() -> FastAPI:
    """构建并配置 FastAPI 应用。

    返回一个完全配置好的 FastAPI 应用，包含中间件、路由和
    异常处理器。此工厂模式允许测试创建一个全新的应用而无副作用。
    """
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        lifespan=lifespan,
    )

    # ---- CORS ----
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ---- Custom middleware (order matters) ----
    from common.middleware.tracing import TracingMiddleware
    from common.middleware.auth import AuthMiddleware
    from common.middleware.factory import FactoryMiddleware
    from common.middleware.rate_limit import RateLimitMiddleware
    from common.middleware.audit import AuditMiddleware

    app.add_middleware(TracingMiddleware)
    app.add_middleware(AuthMiddleware)
    app.add_middleware(FactoryMiddleware)
    app.add_middleware(RateLimitMiddleware, requests_per_minute=60)
    app.add_middleware(AuditMiddleware)

    # ---- Exception handlers ----
    from common.exceptions import QualityPlatformException

    @app.exception_handler(QualityPlatformException)
    async def quality_exception_handler(request, exc: QualityPlatformException):
        """全局异常处理器：将业务异常 QualityPlatformException 转换为 JSON 响应。

        Args:
            request: 当前 HTTP 请求对象。
            exc: 被捕获的业务异常实例。

        Returns:
            JSONResponse: 包含错误码、错误消息和详情的 JSON 响应，HTTP 状态码为 400。
        """
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                },
            },
        )

    @app.exception_handler(401)
    async def auth_exception_handler(request, exc):
        """HTTP 401 异常处理器：将认证失败转换为标准 JSON 响应。

        Args:
            request: 当前 HTTP 请求对象。
            exc: 被捕获的认证异常实例。

        Returns:
            JSONResponse: 包含 "UNAUTHORIZED" 错误码的 JSON 响应，HTTP 状态码为 401。
        """
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "error": {"code": "UNAUTHORIZED", "message": str(exc)},
            },
        )

    # ---- Routers ----
    from apps.api.routers import (
        auth_router,
        rca_router,
        risk_router,
        trace_router,
        report_router,
        copilot_router,
    )
    app.include_router(auth_router.router, prefix="/api/v1/auth", tags=["Auth"])
    app.include_router(rca_router.router, prefix="/api/v1/rca", tags=["RCA"])
    app.include_router(risk_router.router, prefix="/api/v1/risk", tags=["Risk"])
    app.include_router(trace_router.router, prefix="/api/v1/trace", tags=["Trace"])
    app.include_router(report_router.router, prefix="/api/v1/report", tags=["Report"])
    app.include_router(copilot_router.router, prefix="/api/v1/copilot", tags=["Copilot"])

    # ---- Health check ----
    @app.get("/health")
    async def health():
        """健康检查端点。

        返回服务状态和版本号，用于负载均衡器或 Kubernetes 探活。

        Returns:
            dict: 包含 status 和 version 字段的字典。
        """
        return {"status": "ok", "version": settings.APP_VERSION}

    return app


# Module-level app instance for ASGI servers (uvicorn, gunicorn)
app = create_app()
