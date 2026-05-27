"""orchestrators/trace_orchestrator/state.py — Trace workflow state definition"""

from typing import Annotated

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class TraceState(TypedDict, total=False):
    """State for the material batch traceability workflow.

    The ``total=False`` marker means all keys are optional, which allows
    the graph to start from a partial initial state and fill in fields as
    nodes execute.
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
