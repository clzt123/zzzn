"""RCA 工作流状态定义。

定义了根因分析工作流在 LangGraph 图执行过程中传递的共享状态结构。
"""

from typing import TypedDict, Annotated

from langgraph.graph.message import add_messages


class RCAState(TypedDict, total=False):
    """RCA 分析工作流的状态字典。

    所有字段均为可选（total=False），因为状态在 LangGraph 各节点间逐步构建。
    每个节点返回部分更新。

    Attributes:
        defect_code: 缺陷代码。
        station: 工位名称。
        production_line: 生产线名称。
        material_batch: 物料批次号。
        equipment_id: 设备 ID。
        symptom: 缺陷症状描述。
        image_url: 缺陷图片 URL（可选）。
        normalized_defect: 标准化后的缺陷分类信息，包含 standardized_type、confidence、reasoning。
        graph_context: 图数据库检索的上下文（相似缺陷和设备历史）。
        rag_context: RAG 知识库检索的上下文（FMEA 等）。
        sql_context: SQL 统计查询的上下文（缺陷趋势等）。
        mes_context: MES 系统数据的上下文（设备状态、物料批次等）。
        reasoning_result: 5-Why 深度推理的 LLM 原始输出。
        root_causes: 最终根因列表，每个根因包含 cause、evidence、confidence。
        confidence: 整体分析置信度（0.0-1.0）。
        similar_cases: 相似历史案例列表。
        recommended_capa: 推荐的纠正与预防措施列表，按优先级分级。
        risk_level: 风险等级（high/medium/low/none）。
        citations: 数据来源引用列表。
        requires_human_review: 是否需要人工审核。
        error: 错误信息（如果有）。
        messages: LangGraph 消息列表（由 add_messages 注解）。
    """

    # Input fields
    defect_code: str
    station: str
    production_line: str
    material_batch: str
    equipment_id: str
    symptom: str
    image_url: str | None

    # Intermediate results
    normalized_defect: dict  # {standardized_type, confidence, reasoning}
    graph_context: list[dict]
    rag_context: list[dict]
    sql_context: list[dict]
    mes_context: list[dict]

    # Reasoning results — raw LLM output from the 5-Why analysis
    reasoning_result: str

    # Final structured output (populated by synthesize node)
    root_causes: list[dict]
    confidence: float
    similar_cases: list[dict]
    recommended_capa: list[dict]
    risk_level: str
    citations: list[str]
    requires_human_review: bool

    # Metadata and error handling
    error: str | None
    messages: Annotated[list, add_messages]
