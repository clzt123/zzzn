"""domain/quality/enums.py — 统一工业术语枚举。

本模块定义了质量领域中使用的所有标准枚举类型，
包括缺陷类型、严重程度、CAPA状态、风险等级、告警类型、用户角色、检验类型和报告类型。
"""
from enum import StrEnum


class DefectType(StrEnum):
    """缺陷类型枚举，涵盖SMT贴片和组装工艺中的常见缺陷。"""
    BRIDGING = "bridging"
    OPEN_CIRCUIT = "open_circuit"
    SHORT = "short"
    MISALIGNMENT = "misalignment"
    TOMBSTONE = "tombstone"
    VOID = "void"
    INSUFFICIENT = "insufficient"
    EXCESS = "excess"
    COLD_JOINT = "cold_joint"
    COMPONENT_MISSING = "component_missing"
    POLARITY_REVERSED = "polarity_reversed"
    OTHER = "other"


class Severity(StrEnum):
    """严重程度枚举，用于标识缺陷或问题的严重等级。"""
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    COSMETIC = "cosmetic"


class CAPAStatus(StrEnum):
    """纠正与预防措施(CAPA)的状态枚举。"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    IMPLEMENTED = "implemented"
    VERIFIED = "verified"
    CLOSED = "closed"
    REJECTED = "rejected"


class RiskLevel(StrEnum):
    """风险等级枚举，用于评估质量风险的严重程度。"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


class AlarmType(StrEnum):
    """告警类型枚举，用于质量监控中的异常告警分类。"""
    SPC_ALERT = "spc_alert"
    CPK_ALERT = "cpk_alert"
    REPEAT_DEFECT = "repeat_defect"
    BATCH_ANOMALY = "batch_anomaly"
    EQUIPMENT_FAULT = "equipment_fault"


class UserRole(StrEnum):
    """用户角色枚举，定义系统中的角色层级和权限分组。"""
    ADMIN = "admin"
    QUALITY_DIRECTOR = "quality_director"
    QUALITY_SUPERVISOR = "quality_supervisor"
    PQE = "pqe"
    SQE = "sqe"
    NPI_ENGINEER = "npi_engineer"
    OPERATOR = "operator"
    VIEWER = "viewer"


class InspectionType(StrEnum):
    """检验类型枚举，用于标识不同的质量检验方法。"""
    AOI = "aoi"
    SPI = "spi"
    ICT = "ict"
    FCT = "fct"
    VISUAL = "visual"
    XRAY = "xray"


class ReportType(StrEnum):
    """报告类型枚举，用于标识质量管理中使用的各类报告格式。"""
    D8 = "8d"
    SCAR = "scar"
    MRB = "mrb"
    DAILY_BRIEF = "daily_brief"
