"""tests for common/events/handlers/"""
import pytest
from common.events.domain_events import (
    DefectDetectedEvent,
    CAPAClosedEvent,
    ReportGeneratedEvent,
    RiskAlertTriggeredEvent,
)


class TestDefectHandler:
    def test_on_defect_detected_normal(self):
        from common.events.handlers.defect_handler import on_defect_detected
        import asyncio

        event = DefectDetectedEvent(
            factory_id="lonhua",
            payload={
                "defect_code": "D-032",
                "severity": "minor",
                "production_line": "SMT-A",
            },
        )
        asyncio.run(on_defect_detected(event))

    def test_on_defect_detected_critical(self):
        from common.events.handlers.defect_handler import on_defect_detected
        import asyncio

        event = DefectDetectedEvent(
            factory_id="lonhua",
            payload={
                "defect_code": "D-001",
                "severity": "critical",
                "production_line": "SMT-A",
            },
        )
        asyncio.run(on_defect_detected(event))

    def test_event_has_required_fields(self):
        event = DefectDetectedEvent(
            factory_id="lonhua",
            payload={"defect_code": "D-032", "severity": "major"},
        )
        assert event.event_id is not None
        assert event.occurred_at is not None
        assert event.payload["defect_code"] == "D-032"
        assert event.factory_id == "lonhua"


class TestCAPAHandler:
    def test_on_capa_closed(self):
        from common.events.handlers.capa_handler import on_capa_closed
        import asyncio

        event = CAPAClosedEvent(
            factory_id="lonhua",
            payload={"capa_id": "CAPA-001", "closed_by": "user-1"},
        )
        asyncio.run(on_capa_closed(event))

    def test_event_has_required_fields(self):
        event = CAPAClosedEvent(
            factory_id="lonhua",
            payload={"capa_id": "CAPA-001"},
        )
        assert event.event_id is not None
        assert event.occurred_at is not None
        assert event.factory_id == "lonhua"


class TestReportHandler:
    def test_on_report_generated_daily_brief(self):
        from common.events.handlers.report_handler import on_report_generated
        import asyncio

        event = ReportGeneratedEvent(
            factory_id="lonhua",
            payload={"report_type": "daily_brief", "report_id": "RPT-001"},
        )
        asyncio.run(on_report_generated(event))

    def test_on_report_generated_8d(self):
        from common.events.handlers.report_handler import on_report_generated
        import asyncio

        event = ReportGeneratedEvent(
            factory_id="lonhua",
            payload={"report_type": "8d", "report_id": "RPT-002"},
        )
        asyncio.run(on_report_generated(event))

    def test_on_risk_alert_triggered_high(self):
        from common.events.handlers.report_handler import on_risk_alert_triggered
        import asyncio

        event = RiskAlertTriggeredEvent(
            factory_id="lonhua",
            payload={
                "risk_level": "high",
                "production_line": "SMT-A",
                "message": "SPC out of control",
                "recommended_action": "Stop line",
            },
        )
        asyncio.run(on_risk_alert_triggered(event))

    def test_on_risk_alert_triggered_low(self):
        from common.events.handlers.report_handler import on_risk_alert_triggered
        import asyncio

        event = RiskAlertTriggeredEvent(
            factory_id="lonhua",
            payload={
                "risk_level": "low",
                "production_line": "SMT-B",
                "message": "Minor variation",
            },
        )
        asyncio.run(on_risk_alert_triggered(event))
