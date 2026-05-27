"""domain/quality/entities.py — domain entities (pure Python, not ORM)"""
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID
from domain.quality.enums import DefectType, Severity, CAPAStatus, RiskLevel


@dataclass
class Defect:
    id: UUID | None = None
    defect_code: str = ""
    defect_type: DefectType = DefectType.OTHER
    severity: Severity = Severity.MINOR
    station: str = ""
    production_line: str = ""
    material_batch: str = ""
    equipment_id: str = ""
    symptom: str = ""
    status: str = "open"
    factory_id: str = ""
    created_at: datetime | None = None


@dataclass
class CAPA:
    id: UUID | None = None
    capa_number: str = ""
    defect_id: UUID | None = None
    action_plan: str = ""
    status: CAPAStatus = CAPAStatus.OPEN
    assigned_to: str = ""
    due_date: datetime | None = None
    factory_id: str = ""


@dataclass
class RCAResult:
    defect_code: str
    root_causes: list[dict] = field(default_factory=list)
    confidence: float = 0.0
    similar_cases: list[dict] = field(default_factory=list)
    recommended_capa: list[dict] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW
    requires_human_review: bool = False
