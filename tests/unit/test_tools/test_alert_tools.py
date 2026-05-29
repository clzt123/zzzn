"""tests/unit/test_tools/test_alert_tools.py — Tests for alert risk assessment tool"""

import pytest
from unittest.mock import AsyncMock

from common.exceptions import PermissionException
from domain.quality.enums import UserRole, RiskLevel
from tools.registry import ToolRegistry, ToolExecutionContext

from tools.alert_tools.risk_assess import (
    RiskAssessInput,
    risk_assess_tool_func,
    register_risk_assess_tool,
)


@pytest.fixture(autouse=True)
def _clear_registry():
    """Ensure a clean registry before every test."""
    ToolRegistry.clear()
    yield
    ToolRegistry.clear()


# ---------------------------------------------------------------------------
# Risk Assess Tool Tests
# ---------------------------------------------------------------------------

class TestRiskAssessTool:
    def test_register_successful(self):
        register_risk_assess_tool()
        tool = ToolRegistry.get("alert.risk_assess")
        assert tool.name == "alert.risk_assess"
        assert tool.category == "alert"
        assert tool.purity == "readonly"
        assert tool.retry_policy is None
        assert UserRole.PQE in tool.required_roles
        assert UserRole.QUALITY_DIRECTOR in tool.required_roles
        assert tool.parameter_schema is RiskAssessInput
        assert tool.timeout_ms == 10000
        assert tool.cache_enabled is False
        assert "alert" in tool.tags
        assert "risk" in tool.tags

    def test_input_schema_valid(self):
        params = RiskAssessInput(defect_count=5, severity="major", line="SMT-L3")
        assert params.defect_count == 5
        assert params.severity == "major"
        assert params.line == "SMT-L3"

    def test_input_schema_rejects_negative_defect_count(self):
        with pytest.raises(Exception):
            RiskAssessInput(defect_count=-1, severity="major", line="SMT-L3")

    def test_input_schema_allows_zero_defect_count(self):
        params = RiskAssessInput(defect_count=0, severity="minor", line="SMT-L1")
        assert params.defect_count == 0

    def test_input_schema_rejects_empty_severity(self):
        with pytest.raises(Exception):
            RiskAssessInput(defect_count=1, severity="", line="SMT-L3")

    def test_input_schema_rejects_empty_line(self):
        with pytest.raises(Exception):
            RiskAssessInput(defect_count=1, severity="minor", line="")

    @pytest.mark.asyncio
    async def test_execute_with_mock_service(self):
        register_risk_assess_tool()
        mock_alert = AsyncMock()
        mock_alert.assess_risk.return_value = {
            "risk_level": RiskLevel.HIGH,
            "affected_line": "SMT-L3",
            "defect_count": 15,
            "recommendation": "Immediate line stop and quarantine recommended",
        }

        params = RiskAssessInput(defect_count=15, severity="critical", line="SMT-L3")
        result = await risk_assess_tool_func(
            params, user_id="u1", factory_id="lonhua", alert_service=mock_alert
        )

        mock_alert.assess_risk.assert_called_once_with(15, "critical", "SMT-L3")
        assert result["risk_level"] == RiskLevel.HIGH
        assert result["affected_line"] == "SMT-L3"
        assert result["defect_count"] == 15
        assert "quarantine" in result["recommendation"]

    @pytest.mark.asyncio
    async def test_execute_medium_risk(self):
        register_risk_assess_tool()
        mock_alert = AsyncMock()
        mock_alert.assess_risk.return_value = {
            "risk_level": RiskLevel.MEDIUM,
            "affected_line": "SMT-L1",
            "defect_count": 7,
            "recommendation": "Increase inspection frequency; notify shift supervisor",
        }

        params = RiskAssessInput(defect_count=7, severity="major", line="SMT-L1")
        result = await risk_assess_tool_func(
            params, user_id="u1", factory_id="lonhua", alert_service=mock_alert
        )

        assert result["risk_level"] == RiskLevel.MEDIUM

    @pytest.mark.asyncio
    async def test_execute_low_risk(self):
        register_risk_assess_tool()
        mock_alert = AsyncMock()
        mock_alert.assess_risk.return_value = {
            "risk_level": RiskLevel.LOW,
            "affected_line": "SMT-L2",
            "defect_count": 2,
            "recommendation": "Continue monitoring; document for weekly review",
        }

        params = RiskAssessInput(defect_count=2, severity="minor", line="SMT-L2")
        result = await risk_assess_tool_func(
            params, user_id="u1", factory_id="lonhua", alert_service=mock_alert
        )

        assert result["risk_level"] == RiskLevel.LOW

    @pytest.mark.asyncio
    async def test_execute_no_service_returns_placeholder(self):
        params = RiskAssessInput(defect_count=1, severity="minor", line="SMT-L1")
        result = await risk_assess_tool_func(
            params, user_id="u1", factory_id="lonhua"
        )
        assert result == {"status": "not_implemented", "message": "Service wiring in Phase 7"}

    @pytest.mark.asyncio
    async def test_execute_permission_denied(self):
        register_risk_assess_tool()
        context = ToolExecutionContext(
            user_id="viewer1",
            factory_id="lonhua",
            user_roles=[UserRole.VIEWER],
        )
        with pytest.raises(PermissionException) as exc_info:
            await ToolRegistry.execute(
                "alert.risk_assess",
                {"defect_count": 1, "severity": "minor", "line": "L1"},
                context,
            )
        assert exc_info.value.code == "TOOL_DENIED"
