"""tools.alert_tools — Alert and risk assessment tools"""

from tools.alert_tools.risk_assess import register_risk_assess_tool


def register_alert_tools() -> None:
    """Register all alert tools with the ToolRegistry."""
    register_risk_assess_tool()
