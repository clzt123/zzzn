"""schemas 包 — 质量AI Copilot 的 Pydantic 数据模型层 (v1.0.0，已冻结)

本包定义了系统中所有的API请求/响应数据结构，采用 Typed Schema First 设计原则。
所有模型使用 Pydantic v2 实现，提供自动数据验证、序列化和类型安全。

模块结构:
    - common: 通用分页、日期筛选、工厂上下文等基础模型
    - auth: 用户认证、令牌和用户资料模型
    - rca: 根因分析 (Root Cause Analysis) 的请求和响应模型
    - risk: 风险评估与告警模型
    - trace: 物料批次追溯模型
    - report: 质量报告生成模型 (8D/SCAR/MRB等)
    - copilot: AI Copilot 聊天交互模型

版本策略:
    Production Hardening: 所有 Schema 锁定在 v1.0.0。
    破坏性变更需按照 versioning-policy.md 升级主版本号。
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
