"""services/alert_service.py"""
from services.base import BaseService
from domain.quality.enums import RiskLevel


class AlertService(BaseService):
    """告警与风险评估服务，根据缺陷统计信息评估产线风险等级并给出建议。

    继承自 BaseService，提供基于缺陷数量和严重程度的风险评估逻辑。
    """

    async def assess_risk(self, defect_count: int, severity: str, line: str) -> dict:
        """根据缺陷数量和严重程度评估产线风险等级。

        评估规则：
        - 缺陷数 > 10 或严重程度为 "critical" -> HIGH
        - 缺陷数 > 5 或严重程度为 "major" -> MEDIUM
        - 其他情况 -> LOW

        Args:
            defect_count: 缺陷数量。
            severity: 缺陷严重程度（critical、major、minor）。
            line: 受影响的产线名称。

        Returns:
            dict: 包含 risk_level、affected_line、defect_count 和 recommendation 的评估结果。
        """
        if defect_count > 10 or severity == "critical":
            level = RiskLevel.HIGH
        elif defect_count > 5 or severity == "major":
            level = RiskLevel.MEDIUM
        else:
            level = RiskLevel.LOW
        return {
            "risk_level": level,
            "affected_line": line,
            "defect_count": defect_count,
            "recommendation": self._recommend(level),
        }

    def _recommend(self, level: RiskLevel) -> str:
        """根据风险等级生成处置建议文本。

        Args:
            level: 风险等级枚举值。

        Returns:
            str: 处置建议描述文本。
        """
        if level == RiskLevel.HIGH:
            return "Immediate line stop and quarantine recommended"
        elif level == RiskLevel.MEDIUM:
            return "Increase inspection frequency; notify shift supervisor"
        return "Continue monitoring; document for weekly review"
