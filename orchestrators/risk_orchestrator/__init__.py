"""风险评估编排器模块。

提供生产线质量风险评估功能，综合 SPC 数据、缺陷趋势、设备历史
和 FMEA 知识，生成风险评估报告和预防措施建议。
"""

from orchestrators.risk_orchestrator.orchestrator import RiskOrchestrator

__all__ = ["RiskOrchestrator"]
