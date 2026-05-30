"""物料批次追溯编排器模块。

通过 Neo4j 生产知识图谱追踪物料批次流向，识别受影响工单和产品，
结合 MES 数据生成隔离风险分析和处置建议。
"""

from langgraph.graph import StateGraph

from orchestrators.base import BaseOrchestrator
from orchestrators.trace_orchestrator.graph import build_trace_graph


class TraceOrchestrator(BaseOrchestrator):
    """物料批次追溯与影响分析编排器。

    遍历 Neo4j 生产知识图谱，通过 BOM 结构追踪物料批次流向，
    识别受影响的工单，利用 MES 数据丰富信息，生成包含
    建议处置措施的隔离风险分析报告。

    Attributes:
        name: 编排器唯一标识符，固定为 "trace"。
    """

    @property
    def name(self) -> str:
        """返回编排器名称。

        Returns:
            编排器名称 "trace"。
        """
        return "trace"

    def build_graph(self) -> StateGraph:
        """构建批次追溯的 LangGraph 工作流图。

        Returns:
            未编译的 StateGraph 实例。
        """
        return build_trace_graph()
