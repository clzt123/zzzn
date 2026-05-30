"""RCA 根因分析编排器。

基于 5-Why 方法执行根因分析，通过并行上下文检索和深度推理生成结构化分析报告。
"""

from orchestrators.base import BaseOrchestrator
from orchestrators.rca_orchestrator.graph import build_rca_graph


class RCAOrchestrator(BaseOrchestrator):
    """根因分析（Root Cause Analysis）编排器。

    使用 5-Why 方法执行根因分析，包含并行上下文检索（Graph + RAG + SQL + MES）、
    使用推理模型进行深度分析，以及将结果结构化为 RCAAnalyzeResponse。

    Attributes:
        name: 编排器唯一标识符，固定为 "rca"。
    """

    @property
    def name(self) -> str:
        """返回编排器名称。

        Returns:
            编排器名称 "rca"。
        """
        return "rca"

    def build_graph(self):
        """构建 RCA 根因分析的 LangGraph 工作流图。

        Returns:
            未编译的 StateGraph 实例。
        """
        return build_rca_graph()
