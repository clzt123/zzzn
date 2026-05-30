"""追溯工作流状态定义。

定义了物料批次追溯编排器在 LangGraph 图执行过程中传递的共享状态结构。
"""

from typing import Annotated

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class TraceState(TypedDict, total=False):
    """物料批次追溯工作流的状态字典。

    total=False 标记表示所有键均为可选，允许图从部分初始状态开始运行，
    各节点逐步填充字段。

    Attributes:
        batch_number: 待追溯的物料批次号。
        max_depth: 图遍历的最大深度。
        include_defects: 是否包含历史缺陷数据。
        traced_nodes: 图遍历追踪到的节点列表。
        impacted_work_orders: 受影响的工单号列表。
        affected_products: 受影响的产品/零件号列表。
        related_defects: 关联的历史缺陷记录。
        mes_work_orders: MES 系统查询的工单详情。
        material_info: MES 系统查询的物料批次信息。
        containment_scope: 隔离范围（line/factory/multi-factory/customer）。
        impact_summary: 影响分析的详细叙述。
        risk_score: 风险评分（0.0-1.0）。
        recommended_actions: 建议的处置措施列表。
        error: 错误信息（如果有）。
        messages: LangGraph 消息列表（由 add_messages 注解）。
    """

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    batch_number: str
    max_depth: int
    include_defects: bool

    # ------------------------------------------------------------------
    # Graph traversal results (populated by trace_graph_node)
    # ------------------------------------------------------------------
    traced_nodes: list[dict]
    impacted_work_orders: list[str]
    affected_products: list[str]
    related_defects: list[dict]

    # ------------------------------------------------------------------
    # MES enrichment (populated by enrich_mes_node)
    # ------------------------------------------------------------------
    mes_work_orders: list[dict]
    material_info: dict

    # ------------------------------------------------------------------
    # Analysis output (populated by analyze_impact_node)
    # ------------------------------------------------------------------
    containment_scope: str
    impact_summary: str
    risk_score: float
    recommended_actions: list[str]

    # ------------------------------------------------------------------
    # Metadata / error handling
    # ------------------------------------------------------------------
    error: str | None
    messages: Annotated[list, add_messages]
