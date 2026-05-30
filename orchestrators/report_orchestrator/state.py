"""报告生成工作流状态定义。

定义了报告生成编排器在 LangGraph 图执行过程中传递的共享状态结构。
"""

from typing import Annotated

from langgraph.graph import add_messages
from typing_extensions import TypedDict


class ReportState(TypedDict, total=False):
    """报告生成编排工作流的状态字典。

    total=False 表示所有键均为可选——初始状态只需提供输入字段，
    中间节点逐步填充其余字段。

    Attributes:
        report_type: 报告类型（"8d"、"scar"、"mrb"、"daily_brief"）。
        defect_code: 缺陷代码（可选）。
        production_line: 生产线名称（可选）。
        batch_number: 批次号（可选）。
        date_range_days: 数据回溯天数。
        defect_data: 从 SQL 收集的缺陷统计数据。
        capa_data: CAPA 状态数据。
        fmea_context: FMEA 知识库检索结果。
        risk_assessment: 风险评估结果。
        report_title: 报告标题。
        sections: 报告章节列表，每项包含 heading 和 content。
        model_used: 生成报告所使用的 LLM 模型。
        error: 错误信息（如果有）。
        messages: LangGraph 消息列表（由 add_messages 注解）。
    """

    # ── Input ──────────────────────────────────────────────────────────
    report_type: str          # "8d", "scar", "mrb", "daily_brief"
    defect_code: str | None
    production_line: str | None
    batch_number: str | None
    date_range_days: int

    # ── Collected data ─────────────────────────────────────────────────
    defect_data: list[dict]
    capa_data: list[dict]
    fmea_context: list[dict]
    risk_assessment: dict

    # ── Generated content ──────────────────────────────────────────────
    report_title: str
    sections: list[dict]       # [{heading, content}, …]
    model_used: str

    # ── Metadata ───────────────────────────────────────────────────────
    error: str | None
    messages: Annotated[list, add_messages]
