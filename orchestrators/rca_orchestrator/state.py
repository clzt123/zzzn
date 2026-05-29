"""orchestrators/rca_orchestrator/state.py — RCA workflow state definition"""
from typing import TypedDict, Annotated

from langgraph.graph.message import add_messages


class RCAState(TypedDict, total=False):
    """Typed state dictionary for the RCA analysis workflow.

    All fields are optional (total=False) because the state is built up
    incrementally across LangGraph nodes. Each node returns a partial update.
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
