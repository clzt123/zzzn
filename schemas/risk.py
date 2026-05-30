"""schemas/risk.py — 风险分析与告警数据模型 (v1.0.0)

本模块定义风险监控和告警系统的 Pydantic 模型，包括:
    - RiskAlertItem: 风险告警项，描述单个告警的详细信息
    - RiskDashboardResponse: 风险仪表盘聚合响应

这些模型用于质量风险实时监控、告警推送和仪表盘展示。
"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from typing import Literal


class RiskAlertItem(BaseModel):
    """风险告警项模型。

    描述由质量监控系统自动触发的单个风险告警。

    属性:
        alert_id: 告警唯一标识符。
        alert_type: 告警类型，如 "cpk_deviation"、"defect_rate_spike" 等。
        risk_level: 风险等级，可选值为 "high"、"medium"、"low"、"none"。
        affected_line: 受影响的产线编号。
        description: 告警详细描述。
        triggered_at: 告警触发时间（ISO 格式字符串）。
        acknowledged: 是否已确认，默认 False（未确认）。

    验证规则:
        - risk_level 必须为四个预定义等级之一
    """
    alert_id: str
    alert_type: str
    risk_level: Literal["high", "medium", "low", "none"]
    affected_line: str
    description: str
    triggered_at: str
    acknowledged: bool = False


class RiskDashboardResponse(BaseModel):
    """风险仪表盘响应模型。

    聚合当前工厂的风险状态数据，用于前端仪表盘展示。

    属性:
        active_alerts: 当前活跃告警列表。
        risk_summary: 风险摘要统计字典，包含各级别告警数量、总体风险评分等。
        cpk_trend: CPK (过程能力指数) 趋势数据列表，每项包含时间戳和 CPK 值。
    """
    active_alerts: list[RiskAlertItem] = Field(default_factory=list)
    risk_summary: dict = Field(default_factory=dict)
    cpk_trend: list[dict] = Field(default_factory=list)
