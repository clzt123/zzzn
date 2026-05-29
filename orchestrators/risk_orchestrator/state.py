"""Risk workflow state"""

from typing import Annotated

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class RiskState(TypedDict, total=False):
    """State for the risk assessment workflow.

    The ``total=False`` marker means all keys are optional, which allows
    the graph to start from a partial initial state and fill in fields as
    nodes execute.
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
