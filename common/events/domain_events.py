"""common/events/domain_events.py — 具体领域事件定义。

定义质量AI协作平台中各类业务场景的领域事件类型，
包括缺陷检测、CAPA关闭、风险告警、报告生成和RCA分析完成等事件。
"""

from typing import Literal
from common.events.base import DomainEvent


class DefectDetectedEvent(DomainEvent):
    """缺陷检测事件，当系统检测到新的质量缺陷时触发。"""
    event_type: Literal["defect.detected"] = "defect.detected"


class CAPAClosedEvent(DomainEvent):
    """CAPA关闭事件，当纠正与预防措施（CAPA）流程完成关闭时触发。"""
    event_type: Literal["capa.closed"] = "capa.closed"


class RiskAlertTriggeredEvent(DomainEvent):
    """风险告警触发事件，当质量风险评估触发告警阈值时触发。"""
    event_type: Literal["risk.alert_triggered"] = "risk.alert_triggered"


class ReportGeneratedEvent(DomainEvent):
    """报告生成事件，当质量报告（日报、周报等）生成完成时触发。"""
    event_type: Literal["report.generated"] = "report.generated"


class RCAAnalysisCompletedEvent(DomainEvent):
    """RCA分析完成事件，当根本原因分析（Root Cause Analysis）完成时触发。"""
    event_type: Literal["rca.completed"] = "rca.completed"
