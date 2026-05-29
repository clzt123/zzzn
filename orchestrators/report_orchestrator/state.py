"""orchestrators/report_orchestrator/state.py — Report generation state schema"""
from typing import Annotated

from langgraph.graph import add_messages
from typing_extensions import TypedDict


class ReportState(TypedDict, total=False):
    """State for the report generation orchestration workflow.

    total=False means all keys are optional — the initial state only needs
    the input fields; intermediate nodes fill in the rest.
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
