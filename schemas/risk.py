"""schemas/risk.py — risk analysis schemas (v1.0.0)"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from typing import Literal


class RiskAlertItem(BaseModel):
    alert_id: str
    alert_type: str
    risk_level: Literal["high", "medium", "low", "none"]
    affected_line: str
    description: str
    triggered_at: str
    acknowledged: bool = False


class RiskDashboardResponse(BaseModel):
    active_alerts: list[RiskAlertItem] = Field(default_factory=list)
    risk_summary: dict = Field(default_factory=dict)
    cpk_trend: list[dict] = Field(default_factory=list)
