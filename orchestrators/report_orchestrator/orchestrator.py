"""报告生成编排器。

支持 8D、SCAR、MRB 和每日简报等质量报告类型的自动生成。
"""

from orchestrators.base import BaseOrchestrator
from orchestrators.report_orchestrator.graph import build_report_graph


class ReportOrchestrator(BaseOrchestrator):
    """自动化质量报告生成编排器。

    支持的报告类型: 8d、scar、mrb、daily_brief。

    工作流（4 个节点）:
      1. collect_data    —— 并行从 SQL、RAG、Alert 工具收集数据
      2. generate_outline —— LLM 生成报告章节结构
      3. generate_sections —— LLM 填充每个章节的内容
      4. assemble_report —— 组装包含元数据的最终报告

    Attributes:
        name: 编排器唯一标识符，固定为 "report"。
    """

    @property
    def name(self) -> str:
        """返回编排器名称。

        Returns:
            编排器名称 "report"。
        """
        return "report"

    def build_graph(self):
        """构建报告生成的 LangGraph 工作流图。

        Returns:
            未编译的 StateGraph 实例。
        """
        return build_report_graph()
