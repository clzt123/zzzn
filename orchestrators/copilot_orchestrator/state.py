"""CopilotOrchestrator LangGraph 工作流的状态定义。

定义了 Copilot 编排器在 LangGraph 图执行过程中传递的共享状态结构。
"""

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class CopilotState(TypedDict, total=False):
    """CopilotOrchestrator LangGraph 工作流中的共享状态。

    此 TypedDict 定义了图的共享状态模式。标记为 total=False 的字段为可选字段。

    Attributes:
        user_message: 用户输入的原始消息。
        conversation_id: 对话 ID，用于多轮对话追踪。
        user_roles: 用户角色列表，用于权限控制。
        detected_intent: 检测到的用户意图类型（sql_query / cypher_query / rag_search / agent_task / general_qa / clarification）。
        query_name: 匹配到的查询名称。
        params: 从用户消息中提取的查询参数。
        agent_name: 代理任务类型（"rca"、"risk"、"trace"、"report"）。
        query_result: 查询执行的结果。
        rag_results: RAG 知识库检索结果列表。
        agent_result: 子编排器代理的执行结果。
        response_message: 返回给用户的最终响应消息。
        data: 附加的结构化数据。
        citations: 引用来源列表。
        sources: 数据来源详情列表。
        confidence: 意图检测的置信度（0.0-1.0）。
        requires_clarification: 是否需要向用户追问澄清。
        error: 错误信息（如果有）。
        messages: LangGraph 消息列表（由 add_messages 注解）。
    """

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    user_message: str
    conversation_id: str | None
    user_roles: list[str]

    # ------------------------------------------------------------------
    # Intent detection
    # ------------------------------------------------------------------
    detected_intent: str  # sql_query / cypher_query / rag_search / agent_task / general_qa / clarification
    query_name: str | None
    params: dict | None
    agent_name: str | None  # "rca", "risk", "trace", "report" for agent_task intent

    # ------------------------------------------------------------------
    # Execution results
    # ------------------------------------------------------------------
    query_result: dict | None
    rag_results: list[dict]
    agent_result: dict | None

    # ------------------------------------------------------------------
    # Response
    # ------------------------------------------------------------------
    response_message: str
    data: dict | None
    citations: list[str]
    sources: list[dict]
    confidence: float
    requires_clarification: bool

    # ------------------------------------------------------------------
    # Metadata
    # ------------------------------------------------------------------
    error: str | None
    messages: Annotated[list, add_messages]
