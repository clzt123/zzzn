"""domain/quality/entities.py — 领域实体（纯Python，非ORM模型）。

本模块定义了质量领域的核心实体，使用 dataclass 实现，
不依赖于任何ORM框架，保持领域层的纯粹性。
"""

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID
from domain.quality.enums import DefectType, Severity, CAPAStatus, RiskLevel


@dataclass
class Defect:
    """缺陷实体，表示生产过程中发现的质量缺陷。

    Attributes:
        id: 缺陷唯一标识符(UUID)。
        defect_code: 缺陷编码，如 D-001。
        defect_type: 缺陷类型枚举。
        severity: 严重程度枚举。
        station: 发现缺陷的工位。
        production_line: 生产线标识。
        material_batch: 关联的物料批次号。
        equipment_id: 关联的设备标识。
        symptom: 缺陷症状描述。
        status: 缺陷状态（如 open, closed）。
        factory_id: 工厂标识。
        created_at: 缺陷创建时间。
    """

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
    """纠正与预防措施(CAPA)实体。

    Attributes:
        id: CAPA唯一标识符(UUID)。
        capa_number: CAPA编号。
        defect_id: 关联的缺陷ID。
        action_plan: 纠正与预防行动计划描述。
        status: CAPA状态枚举。
        assigned_to: 责任人。
        due_date: 截止日期。
        factory_id: 工厂标识。
    """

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
    """根因分析(RCA)结果实体。

    Attributes:
        defect_code: 关联的缺陷编码。
        root_causes: 根因列表，每项为包含根因信息的字典。
        confidence: 分析置信度(0.0-1.0)。
        similar_cases: 相似案例列表。
        recommended_capa: 推荐的纠正与预防措施列表。
        risk_level: 风险等级评估结果。
        requires_human_review: 是否需要人工复核。
    """

    defect_code: str
    root_causes: list[dict] = field(default_factory=list)
    confidence: float = 0.0
    similar_cases: list[dict] = field(default_factory=list)
    recommended_capa: list[dict] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW
    requires_human_review: bool = False
