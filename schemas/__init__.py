"""schemas package — Schema v1.0.0 (Frozen)

Production Hardening: All schemas locked at v1.0.0.
Breaking changes require bumping major version per versioning-policy.md.
"""

__version__ = "1.0.0"

from schemas.common import PaginatedResponse, DateRangeFilter, FactoryContext
from schemas.auth import LoginRequest, TokenResponse, UserProfile
from schemas.rca import RCAAnalyzeRequest, RCAAnalyzeResponse
from schemas.risk import RiskAlertItem, RiskDashboardResponse
from schemas.trace import BatchTraceRequest, TraceResponse
from schemas.report import ReportGenerateRequest, ReportResponse
from schemas.copilot import CopilotChatRequest, CopilotChatResponse

__all__ = [
    "__version__",
    "PaginatedResponse",
    "DateRangeFilter",
    "FactoryContext",
    "LoginRequest",
    "TokenResponse",
    "UserProfile",
    "RCAAnalyzeRequest",
    "RCAAnalyzeResponse",
    "RiskAlertItem",
    "RiskDashboardResponse",
    "BatchTraceRequest",
    "TraceResponse",
    "ReportGenerateRequest",
    "ReportResponse",
    "CopilotChatRequest",
    "CopilotChatResponse",
]
