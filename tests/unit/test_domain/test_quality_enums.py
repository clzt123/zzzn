"""tests/unit/test_domain/test_quality_enums.py"""
from domain.quality.enums import DefectType, Severity, CAPAStatus, RiskLevel, UserRole


class TestQualityEnums:
    def test_defect_type_values(self):
        assert DefectType.BRIDGING == "bridging"
        assert DefectType.OPEN_CIRCUIT == "open_circuit"
        assert isinstance(DefectType.BRIDGING, str)

    def test_severity_values(self):
        assert Severity.CRITICAL == "critical"
        assert Severity.MAJOR == "major"

    def test_capa_status_values(self):
        assert CAPAStatus.OPEN == "open"
        assert CAPAStatus.CLOSED == "closed"

    def test_risk_level_values(self):
        assert RiskLevel.HIGH == "high"
        assert RiskLevel.LOW == "low"

    def test_user_role_values(self):
        assert UserRole.ADMIN == "admin"
        assert UserRole.PQE == "pqe"
        assert UserRole.SQE == "sqe"

    def test_string_comparison(self):
        assert DefectType.BRIDGING == "bridging"
        assert str(DefectType.BRIDGING) == "bridging"
