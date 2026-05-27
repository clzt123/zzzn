"""FastAPI dependency injection"""
from fastapi import Depends, Header, Request
from common.exceptions import PermissionException
from configs.settings import settings

try:
    from jose import jwt, JWTError
except ImportError:
    jwt = None  # type: ignore
    JWTError = Exception  # type: ignore


async def get_current_user(
    authorization: str = Header(default=""),
    x_factory_id: str = Header(default="lonhua"),
) -> dict:
    """Extract JWT claims from Authorization header.

    Returns a dict with user_id, username, role, factory_id.
    """
    if not authorization.startswith("Bearer "):
        raise PermissionException(code="NO_TOKEN", message="Missing Bearer token")
    if jwt is None:
        raise PermissionException(code="JWT_UNAVAILABLE", message="jose library not installed")
    try:
        token = authorization.split(" ", 1)[1]
        payload = jwt.decode(
            token, settings.jwt.SECRET_KEY, algorithms=[settings.jwt.ALGORITHM]
        )
        return {
            "user_id": payload.get("sub", "unknown"),
            "username": payload.get("username", "unknown"),
            "role": payload.get("role", "viewer"),
            "factory_id": payload.get("factory_id", x_factory_id),
        }
    except JWTError:
        raise PermissionException(code="INVALID_TOKEN", message="Token invalid or expired")


def require_role(*allowed_roles: str):
    """Role-based access control dependency.

    Usage:
        @router.get("/admin")
        async def admin_route(user: dict = Depends(require_role("admin"))):
            ...
    """
    async def checker(user: dict = Depends(get_current_user)) -> dict:
        user_role_lower = user["role"].lower()
        allowed_lower = [r.lower() for r in allowed_roles]
        if user_role_lower not in allowed_lower:
            raise PermissionException(
                code="ROLE_DENIED",
                message=f"Requires one of: {allowed_roles}",
            )
        return user
    return checker


# Lazy service singletons to avoid import-time overhead
_service_registry: dict = {}


def _get_or_create_service(key: str, factory):
    if key not in _service_registry:
        _service_registry[key] = factory()
    return _service_registry[key]


def _build_rca_app_service():
    from apps.api.application.rca_app_service import RCAApplicationService
    from orchestrators.rca_orchestrator.orchestrator import RCAOrchestrator
    from services.llm_service import LLMService
    from services.model_router import ModelRouter

    def factory():
        llm = LLMService()
        router = ModelRouter()
        orchestrator = RCAOrchestrator(llm, router)
        return RCAApplicationService(
            uow_factory=lambda fid: _NullUoW(fid),
            orchestrator=orchestrator,
        )
    return _get_or_create_service("rca", factory)


def _build_risk_app_service():
    from apps.api.application.risk_app_service import RiskApplicationService
    from orchestrators.risk_orchestrator.orchestrator import RiskOrchestrator
    from services.llm_service import LLMService
    from services.model_router import ModelRouter

    def factory():
        llm = LLMService()
        router = ModelRouter()
        orchestrator = RiskOrchestrator(llm, router)
        return RiskApplicationService(
            uow_factory=lambda fid: _NullUoW(fid),
            orchestrator=orchestrator,
        )
    return _get_or_create_service("risk", factory)


def _build_trace_app_service():
    from apps.api.application.trace_app_service import TraceApplicationService
    from orchestrators.trace_orchestrator.orchestrator import TraceOrchestrator
    from services.llm_service import LLMService
    from services.model_router import ModelRouter

    def factory():
        llm = LLMService()
        router = ModelRouter()
        orchestrator = TraceOrchestrator(llm, router)
        return TraceApplicationService(
            uow_factory=lambda fid: _NullUoW(fid),
            orchestrator=orchestrator,
        )
    return _get_or_create_service("trace", factory)


def _build_report_app_service():
    from apps.api.application.report_app_service import ReportApplicationService
    from orchestrators.report_orchestrator.orchestrator import ReportOrchestrator
    from services.llm_service import LLMService
    from services.model_router import ModelRouter

    def factory():
        llm = LLMService()
        router = ModelRouter()
        orchestrator = ReportOrchestrator(llm, router)
        return ReportApplicationService(
            uow_factory=lambda fid: _NullUoW(fid),
            orchestrator=orchestrator,
        )
    return _get_or_create_service("report", factory)


def _build_copilot_app_service():
    from apps.api.application.copilot_app_service import CopilotApplicationService
    from orchestrators.copilot_orchestrator.orchestrator import CopilotOrchestrator
    from services.llm_service import LLMService
    from services.model_router import ModelRouter

    def factory():
        llm = LLMService()
        router = ModelRouter()
        orchestrator = CopilotOrchestrator(llm, router)
        return CopilotApplicationService(
            uow_factory=lambda fid: _NullUoW(fid),
            orchestrator=orchestrator,
        )
    return _get_or_create_service("copilot", factory)


def get_rca_app_service():
    return _build_rca_app_service()


def get_risk_app_service():
    return _build_risk_app_service()


def get_trace_app_service():
    return _build_trace_app_service()


def get_report_app_service():
    return _build_report_app_service()


def get_copilot_app_service():
    return _build_copilot_app_service()


class _NullUoW:
    """Null Unit of Work for when no real DB is needed (AI-only operations)."""
    def __init__(self, factory_id: str):
        self.factory_id = factory_id
        self.committed = False
        self.rolled_back = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type=None, exc_val=None, exc_tb=None):
        if exc_type is not None and not self.committed:
            await self.rollback()

    async def commit(self):
        self.committed = True

    async def rollback(self):
        self.rolled_back = True
