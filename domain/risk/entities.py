"""domain/risk/entities.py"""
from dataclasses import dataclass, field


@dataclass
class RiskAssessment:
    risk_level: str = "low"
    affected_lines: list[str] = field(default_factory=list)
    probable_defects: list[str] = field(default_factory=list)
    preventive_actions: list[str] = field(default_factory=list)
    cpk_value: float = 0.0
    spc_in_control: bool = True
