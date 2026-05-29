"""FastAPI application factory"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from configs.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — setup and teardown."""
    # Setup on startup
    try:
        from tools import register_all_tools
        register_all_tools()
    except Exception:
        pass  # Tools may already be registered from test fixtures
    yield
    # Cleanup on shutdown


def create_app() -> FastAPI:
    """Build and configure the FastAPI application.

    Returns a fully wired FastAPI app with middleware, routers, and
    exception handlers. This factory pattern allows tests to create
    a fresh app without side effects.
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
        return {"status": "ok", "version": settings.APP_VERSION}

    return app


# Module-level app instance for ASGI servers (uvicorn, gunicorn)
app = create_app()
