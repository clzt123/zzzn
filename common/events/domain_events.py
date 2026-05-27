"""common/events/domain_events.py — concrete domain events"""
from typing import Literal
from common.events.base import DomainEvent


class DefectDetectedEvent(DomainEvent):
    event_type: Literal["defect.detected"] = "defect.detected"


class CAPAClosedEvent(DomainEvent):
    event_type: Literal["capa.closed"] = "capa.closed"


class RiskAlertTriggeredEvent(DomainEvent):
    event_type: Literal["risk.alert_triggered"] = "risk.alert_triggered"


class ReportGeneratedEvent(DomainEvent):
    event_type: Literal["report.generated"] = "report.generated"


class RCAAnalysisCompletedEvent(DomainEvent):
    event_type: Literal["rca.completed"] = "rca.completed"
