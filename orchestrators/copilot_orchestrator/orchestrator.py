"""CopilotOrchestrator 中央对话代理编排器。

作为 Quality AI Copilot 的核心入口，负责意图检测、查询路由和子编排器调度。
"""

from langgraph.graph import StateGraph

from orchestrators.base import BaseOrchestrator
from orchestrators.copilot_orchestrator.graph import build_copilot_graph


class CopilotOrchestrator(BaseOrchestrator):
    """Quality AI Copilot 的中央对话代理。

    检测用户意图，将请求路由到相应的处理器（SQL 查询、Cypher 图遍历、
    RAG 知识搜索），或委托给子编排器（RCA/Risk/Trace/Report），
    最终生成对话响应。

    Attributes:
        name: 编排器唯一标识符，固定为 "copilot"。
    """

    @property
    def name(self) -> str:
        """返回编排器名称。

        Returns:
            编排器名称 "copilot"。
        """
        return "copilot"

    def build_graph(self) -> StateGraph:
        """构建 Copilot 编排器的 LangGraph 工作流图。

        Returns:
            未编译的 StateGraph 实例，由基类负责编译。
        """
        return build_copilot_graph()
