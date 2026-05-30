"""风险评估编排器模块。

综合 SPC 数据、缺陷趋势、设备历史和 FMEA 知识，对生产线进行质量风险评估，
生成结构化的风险等级、告警和预防措施建议。
"""

from langgraph.graph import StateGraph

from orchestrators.base import BaseOrchestrator
from orchestrators.risk_orchestrator.graph import build_risk_graph


class RiskOrchestrator(BaseOrchestrator):
    """生产线质量风险评估编排器。

    综合 SPC 数据、缺陷趋势、设备历史和 FMEA 知识，
    生成包含风险等级、告警和预防措施的风险评估报告。

    Attributes:
        name: 编排器唯一标识符，固定为 "risk"。
    """

    @property
    def name(self) -> str:
        """返回编排器名称。

        Returns:
            编排器名称 "risk"。
        """
        return "risk"

    def build_graph(self) -> StateGraph:
        """构建风险评估的 LangGraph 工作流图。

        Returns:
            未编译的 StateGraph 实例。
        """
        return build_risk_graph()
