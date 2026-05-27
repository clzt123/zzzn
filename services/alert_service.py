"""services/alert_service.py"""
from services.base import BaseService
from domain.quality.enums import RiskLevel


class AlertService(BaseService):
    async def assess_risk(self, defect_count: int, severity: str, line: str) -> dict:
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
        if level == RiskLevel.HIGH:
            return "Immediate line stop and quarantine recommended"
        elif level == RiskLevel.MEDIUM:
            return "Increase inspection frequency; notify shift supervisor"
        return "Continue monitoring; document for weekly review"
