"""风险评估 LangGraph 工作流图定义。

三节点流水线:
1. collect_data_node  — 并行工具调用（SQL + Graph + RAG）
2. assess_risk_node   — 深度推理确定风险等级
3. generate_alerts_node — 生成结构化告警和预防措施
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
    """从 LLM 响应中尽力提取 JSON 对象。

    某些推理模型会将 JSON 包裹在 markdown 代码块中或在末尾附加说明文字。
    此辅助函数在解析前剥离这些多余内容。

    Args:
        raw: LLM 的原始文本响应。
        default: 解析失败时返回的默认字典。

    Returns:
        解析后的 JSON 字典，或解析失败时的默认值。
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
    """并行收集缺陷统计、设备历史和 FMEA 知识。

    通过 ToolRegistry 执行三个工具调用:

    * ``sql.query_executor`` — 按工位查询缺陷趋势
    * ``graph.equipment_risk`` — 设备缺陷历史
    * ``rag.fmea_search`` — FMEA 知识库检索

    Args:
        state: 风险工作流状态，包含 production_line 和 time_window_days。
        config: LangGraph 运行配置，包含 ToolExecutionContext。

    Returns:
        包含 defect_stats、equipment_history、fmea_context 和 error 的字典。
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
    """调用推理模型根据收集的数据确定风险等级。

    使用 deepseek-reasoner 模型综合分析缺陷趋势、设备历史和 FMEA 知识，
    输出风险等级、评估说明、可能的缺陷和受影响产线。

    Args:
        state: 风险工作流状态，包含已收集的数据。
        config: LangGraph 运行配置，包含 llm_service 和 model_router。

    Returns:
        包含 risk_level、risk_assessment、probable_defects、affected_lines、
        cpk_value 和 spc_in_control 的字典。
    """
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
    """根据风险评估结果生成结构化告警和预防措施。

    使用 deepseek-chat 将风险评估结果转换为具体的告警项和可执行的预防措施建议。

    Args:
        state: 风险工作流状态，包含风险评估结果。
        config: LangGraph 运行配置，包含 llm_service 和 model_router。

    Returns:
        包含 alerts 和 preventive_actions 的字典。
    """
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
    """根据数据收集结果决定是否继续风险评估流程。

    如果数据收集阶段出现错误，直接结束工作流。

    Args:
        state: 风险工作流状态。

    Returns:
        "assess_risk" 继续评估，或 "end" 结束工作流。
    """
    if state.get("error"):
        return "end"
    return "assess_risk"


# ---------------------------------------------------------------------------
# Normalisation helpers
# ---------------------------------------------------------------------------

def _normalise_to_list(value: object) -> list[dict]:
    """确保数值为字典列表格式。

    某些工具（如 ``sql.query_executor``）返回单个包含 query_name、template、
    params、status 的字典而非行列表。此函数统一处理两种格式。

    Args:
        value: 待规范化的原始值。

    Returns:
        规范化后的字典列表。
    """
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    # Fallback: wrap anything else
    return [{"value": value}] if value is not None else []


def _normalise_str_list(value: object) -> list[str]:
    """将混合类型的列表规范化为字符串列表。

    Args:
        value: 待规范化的原始值。

    Returns:
        字符串列表，如果输入不是列表则返回空列表。
    """
    if not isinstance(value, list):
        return []
    return [str(item) for item in value]


def _normalise_alerts(raw_alerts: object) -> list[dict]:
    """确保每个告警字典包含期望的键，并为缺失键提供合理默认值。

    Args:
        raw_alerts: 原始告警数据。

    Returns:
        规范化后的告警字典列表，每个告警包含 alarm_type、severity、
        line、message 和 suggested_action。
    """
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
    """构建三节点风险评估 StateGraph。

    流程图:

        START
          |
    collect_data_node
          |
     [has error?] -- yes --> END
          |
         no
          |
    assess_risk_node
          |
    generate_alerts_node
          |
         END

    Returns:
        已配置但未编译的 StateGraph 实例。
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
