"""风险评估工作流状态定义。

定义了风险评估编排器在 LangGraph 图执行过程中传递的共享状态结构。
"""

from typing import Annotated

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class RiskState(TypedDict, total=False):
    """风险评估工作流的状态字典。

    total=False 标记表示所有键均为可选，允许图从部分初始状态开始运行，
    各节点逐步填充字段。

    Attributes:
        production_line: 待评估的生产线名称。
        time_window_days: 数据回溯时间窗口（天）。
        factory_id: 工厂标识。
        defect_stats: SQL 查询的缺陷统计数据。
        equipment_history: 图数据库查询的设备历史数据。
        fmea_context: RAG 知识库检索的 FMEA 数据。
        risk_level: 评估得出的风险等级（high/medium/low/none）。
        risk_assessment: 详细的风险评估叙述。
        probable_defects: 预测可能出现的缺陷类型列表。
        affected_lines: 受影响的生产线列表。
        cpk_value: 过程能力指数 Cpk 值（可选）。
        spc_in_control: SPC 统计过程是否受控。
        alerts: 生成的结构化告警列表。
        preventive_actions: 推荐的预防措施列表。
        error: 错误信息（如果有）。
        messages: LangGraph 消息列表（由 add_messages 注解）。
    """

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    production_line: str
    time_window_days: int
    factory_id: str

    # ------------------------------------------------------------------
    # Intermediate (populated by collect_data_node)
    # ------------------------------------------------------------------
    defect_stats: list[dict]
    equipment_history: list[dict]
    fmea_context: list[dict]

    # ------------------------------------------------------------------
    # Assessment (populated by assess_risk_node)
    # ------------------------------------------------------------------
    risk_level: str
    risk_assessment: str
    probable_defects: list[str]
    affected_lines: list[str]
    cpk_value: float | None
    spc_in_control: bool

    # ------------------------------------------------------------------
    # Output (populated by generate_alerts_node)
    # ------------------------------------------------------------------
    alerts: list[dict]
    preventive_actions: list[str]

    # ------------------------------------------------------------------
    # Metadata / error handling
    # ------------------------------------------------------------------
    error: str | None
    messages: Annotated[list, add_messages]
