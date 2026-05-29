"""orchestrators/copilot_orchestrator/state.py — CopilotState for the CopilotOrchestrator LangGraph workflow"""

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class CopilotState(TypedDict, total=False):
    """State carried through the CopilotOrchestrator LangGraph workflow.

    This TypedDict is the shared state schema for the graph. Fields tagged
    total=False are optional.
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
