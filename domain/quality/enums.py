"""domain/quality/enums.py — unified industrial terminology enumerations"""
from enum import StrEnum


class DefectType(StrEnum):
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
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    COSMETIC = "cosmetic"


class CAPAStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    IMPLEMENTED = "implemented"
    VERIFIED = "verified"
    CLOSED = "closed"
    REJECTED = "rejected"


class RiskLevel(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


class AlarmType(StrEnum):
    SPC_ALERT = "spc_alert"
    CPK_ALERT = "cpk_alert"
    REPEAT_DEFECT = "repeat_defect"
    BATCH_ANOMALY = "batch_anomaly"
    EQUIPMENT_FAULT = "equipment_fault"


class UserRole(StrEnum):
    ADMIN = "admin"
    QUALITY_DIRECTOR = "quality_director"
    QUALITY_SUPERVISOR = "quality_supervisor"
    PQE = "pqe"
    SQE = "sqe"
    NPI_ENGINEER = "npi_engineer"
    OPERATOR = "operator"
    VIEWER = "viewer"


class InspectionType(StrEnum):
    AOI = "aoi"
    SPI = "spi"
    ICT = "ict"
    FCT = "fct"
    VISUAL = "visual"
    XRAY = "xray"


class ReportType(StrEnum):
    D8 = "8d"
    SCAR = "scar"
    MRB = "mrb"
    DAILY_BRIEF = "daily_brief"
