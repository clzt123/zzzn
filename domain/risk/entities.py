"""domain/risk/entities.py — 风险评估领域实体。

本模块定义了风险评估相关的领域实体，用于质量风险分析和预防措施管理。
"""

from dataclasses import dataclass, field


@dataclass
class RiskAssessment:
    """风险评估实体，汇总质量风险评估结果。

    Attributes:
        risk_level: 风险等级（如 low, medium, high）。
        affected_lines: 受影响的生产线列表。
        probable_defects: 可能发生的缺陷类型列表。
        preventive_actions: 推荐的预防措施列表。
        cpk_value: 过程能力指数(CPK)值。
        spc_in_control: 统计过程控制(SPC)是否处于受控状态。
    """

    risk_level: str = "low"
    affected_lines: list[str] = field(default_factory=list)
    probable_defects: list[str] = field(default_factory=list)
    preventive_actions: list[str] = field(default_factory=list)
    cpk_value: float = 0.0
    spc_in_control: bool = True
