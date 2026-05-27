"""Risk assessment LangGraph workflow.

Three-node pipeline:
1. collect_data_node  — parallel tool calls (SQL + Graph + RAG)
2. assess_risk_node   — deep reasoning risk level determination
3. generate_alerts_node — structured alerts + preventive actions
"""

import asyncio
import json

from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, StateGraph

from orchestrators.risk_orchestrator.prompts import (
    ALERT_GENERATION_PROMPT,
    RISK_ASSESSMENT_PROMPT,
)
from orchestrators.risk_orchestrator.state import RiskState
from tools.registry import ToolExecutionContext, ToolRegistry


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _parse_json_response(raw: str, default: dict | None = None) -> dict:
    """Best-effort JSON extraction from an LLM response.

    Some reasoning models wrap JSON in markdown fences or emit trailing
    commentary.  This helper strips those artifacts before parsing.
    """
    if default is None:
        default = {}

    text = raw.strip()

    # Strip markdown code fences if present
    if text.startswith("```"):
        lines = text.splitlines()
        # Remove opening fence (optional language tag) and closing fence
        if len(lines) > 2 and lines[0].startswith("```") and lines[-1].startswith("```"):
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        text = "\n".join(lines).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find JSON object between braces
        brace_start = text.find("{")
        brace_end = text.rfind("}")
        if brace_start != -1 and brace_end != -1 and brace_end > brace_start:
            try:
                return json.loads(text[brace_start : brace_end + 1])
            except json.JSONDecodeError:
                pass
        return default


# ---------------------------------------------------------------------------
# Node implementations
# ---------------------------------------------------------------------------

async def collect_data_node(state: RiskState, config: RunnableConfig) -> dict:
    """Gather defect stats, equipment history, and FMEA knowledge in parallel.

    Executes three tool calls via ToolRegistry:

    * ``sql.query_executor`` — defect trend by station
    * ``graph.equipment_risk`` — equipment defect history
    * ``rag.fmea_search`` — FMEA knowledge base
    """
    context: ToolExecutionContext = config["configurable"]["context"]
    production_line = state.get("production_line", "")
    time_window_days = state.get("time_window_days", 30)

    try:
        defect_task = ToolRegistry.execute(
            "sql.query_executor",
            {
                "query_name": "defect_trend_by_station",
                "params": {
                    "station": production_line,
                    "days": time_window_days,
                },
            },
            context,
        )

        equipment_task = ToolRegistry.execute(
            "graph.equipment_risk",
            {
                "equipment_code": production_line,
                "limit": 20,
            },
            context,
        )

        fmea_task = ToolRegistry.execute(
            "rag.fmea_search",
            {
                "query": f"quality defects failure modes on production line {production_line}",
                "top_k": 5,
            },
            context,
        )

        results = await asyncio.gather(defect_task, equipment_task, fmea_task)
        defect_stats_raw, equipment_history_raw, fmea_context_raw = results

        # Normalise: some tools return dict (sql) others return list
        defect_stats = _normalise_to_list(defect_stats_raw)
        equipment_history = _normalise_to_list(equipment_history_raw)
        fmea_context = _normalise_to_list(fmea_context_raw)

        return {
            "defect_stats": defect_stats,
            "equipment_history": equipment_history,
            "fmea_context": fmea_context,
            "error": None,
        }

    except Exception as exc:
        return {
            "error": f"Data collection failed: {exc}",
            "defect_stats": [],
            "equipment_history": [],
            "fmea_context": [],
        }


async def assess_risk_node(state: RiskState, config: RunnableConfig) -> dict:
    """Call deepseek-reasoner to determine risk level from collected data."""
    llm = config["configurable"]["llm_service"]
    router = config["configurable"]["model_router"]

    target = router.route("risk.level_assessment")  # deepseek-reasoner

    prompt = RISK_ASSESSMENT_PROMPT.format(
        production_line=state.get("production_line", "unknown"),
        defect_stats=json.dumps(state.get("defect_stats", []), ensure_ascii=False),
        equipment_history=json.dumps(state.get("equipment_history", []), ensure_ascii=False),
        fmea_context=json.dumps(state.get("fmea_context", []), ensure_ascii=False),
    )

    messages = [{"role": "user", "content": prompt}]

    try:
        response = await llm.chat(target.model, messages, max_tokens=target.max_tokens)
    except Exception as exc:
        return {
            "error": f"Risk assessment LLM call failed: {exc}",
            "risk_level": "none",
            "risk_assessment": "",
            "probable_defects": [],
            "affected_lines": [],
        }

    parsed = _parse_json_response(response)

    return {
        "risk_level": str(parsed.get("risk_level", "none")).lower(),
        "risk_assessment": str(parsed.get("risk_assessment", response)),
        "probable_defects": _normalise_str_list(parsed.get("probable_defects", [])),
        "affected_lines": _normalise_str_list(parsed.get("affected_lines", [])),
        "cpk_value": parsed.get("cpk_value"),
        "spc_in_control": bool(parsed.get("spc_in_control", False)),
        "messages": [{"role": "assistant", "content": response}],
        "error": None,
    }


async def generate_alerts_node(state: RiskState, config: RunnableConfig) -> dict:
    """Generate structured alerts and preventive actions via deepseek-chat."""
    llm = config["configurable"]["llm_service"]
    router = config["configurable"]["model_router"]

    target = router.route("risk.alert_explanation")  # deepseek-chat

    prompt = ALERT_GENERATION_PROMPT.format(
        production_line=state.get("production_line", "unknown"),
        risk_level=state.get("risk_level", "none"),
        risk_assessment=state.get("risk_assessment", ""),
        probable_defects=json.dumps(state.get("probable_defects", [])),
        affected_lines=json.dumps(state.get("affected_lines", [])),
        cpk_value=state.get("cpk_value"),
        spc_in_control=state.get("spc_in_control", False),
    )

    messages = [{"role": "user", "content": prompt}]

    try:
        response = await llm.chat(target.model, messages, max_tokens=target.max_tokens)
    except Exception as exc:
        return {
            "error": f"Alert generation LLM call failed: {exc}",
            "alerts": [],
            "preventive_actions": [],
        }

    parsed = _parse_json_response(response)
    alerts = parsed.get("alerts", [])
    preventive_actions = parsed.get("preventive_actions", [])

    return {
        "alerts": _normalise_alerts(alerts),
        "preventive_actions": _normalise_str_list(preventive_actions),
        "messages": [{"role": "assistant", "content": response}],
        "error": None,
    }


# ---------------------------------------------------------------------------
# Conditional routing
# ---------------------------------------------------------------------------

def _should_continue_after_collect(state: RiskState) -> str:
    """Route to assess_risk_node unless an error has already been recorded."""
    if state.get("error"):
        return "end"
    return "assess_risk"


# ---------------------------------------------------------------------------
# Normalisation helpers
# ---------------------------------------------------------------------------

def _normalise_to_list(value: object) -> list[dict]:
    """Ensure the value is a list of dicts.

    Some tools (e.g. ``sql.query_executor``) return a single dict with
    ``query_name``, ``template``, ``params``, ``status`` rather than a
    list of rows.  We handle both forms here.
    """
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    # Fallback: wrap anything else
    return [{"value": value}] if value is not None else []


def _normalise_str_list(value: object) -> list[str]:
    """Normalise mixed list to a list of strings."""
    if not isinstance(value, list):
        return []
    return [str(item) for item in value]


def _normalise_alerts(raw_alerts: object) -> list[dict]:
    """Ensure each alert dict has the expected keys with sensible defaults."""
    expected_keys = {"alarm_type", "severity", "line", "message", "suggested_action"}
    if not isinstance(raw_alerts, list):
        return []

    result: list[dict] = []
    for alert in raw_alerts:
        if not isinstance(alert, dict):
            continue
        entry: dict = {}
        for key in expected_keys:
            entry[key] = str(alert.get(key, ""))
        result.append(entry)
    return result


# ---------------------------------------------------------------------------
# Graph builder
# ---------------------------------------------------------------------------

def build_risk_graph() -> StateGraph:
    """Construct the three-node risk assessment StateGraph.

    Flow:

        START
          |
    collect_data_node
          |
     [has error?] ── yes ──> END
          |
         no
          |
    assess_risk_node
          |
    generate_alerts_node
          |
         END
    """
    graph = StateGraph(RiskState)

    graph.add_node("collect_data", collect_data_node)
    graph.add_node("assess_risk", assess_risk_node)
    graph.add_node("generate_alerts", generate_alerts_node)

    graph.set_entry_point("collect_data")

    graph.add_conditional_edges(
        "collect_data",
        _should_continue_after_collect,
        {
            "assess_risk": "assess_risk",
            "end": END,
        },
    )

    graph.add_edge("assess_risk", "generate_alerts")
    graph.add_edge("generate_alerts", END)

    return graph
