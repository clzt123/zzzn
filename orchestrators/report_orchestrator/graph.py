"""报告生成工作流图定义。

定义了报告生成编排器的 4 节点 LangGraph 工作流：
数据收集、大纲生成、章节撰写和报告组装。
"""

import json
import uuid
from datetime import datetime, timezone

from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END

from orchestrators.report_orchestrator.state import ReportState
from orchestrators.report_orchestrator.prompts import REPORT_OUTLINE_PROMPT, PROMPT_MAP
from services.model_router import ModelTarget


# ── Node functions ──────────────────────────────────────────────────────


async def collect_data_node(state: ReportState, config: RunnableConfig) -> dict:
    """并行收集缺陷统计、CAPA 状态、FMEA 上下文和风险评估数据。

    通过 ToolExecutionContext 和注册的服务工具收集数据。
    当服务尚未接入时（Phase 7），回退到占位数据以保证工作流可运行。

    Args:
        state: 报告工作流状态，包含报告类型、缺陷代码、产线等信息。
        config: LangGraph 运行配置，包含 ToolExecutionContext。

    Returns:
        包含 defect_data、capa_data、fmea_context 和 risk_assessment 的字典。
    """
    ctx = config["configurable"]["context"]
    report_type = state.get("report_type", "daily_brief")
    defect_code = state.get("defect_code")
    production_line = state.get("production_line", "unknown")
    batch_number = state.get("batch_number")

    defect_data: list[dict] = []
    capa_data: list[dict] = []
    fmea_context: list[dict] = []
    risk_assessment: dict = {}

    # ── Collect defect statistics via SQL tool ──────────────────────
    try:
        from tools.sql_tools.query_executor import query_executor_tool_func
        from tools.sql_tools.query_executor import QueryExecutorInput

        defect_result = await query_executor_tool_func(
            QueryExecutorInput(
                query_name="top_defects_by_line",
                params={"line": production_line, "days": state.get("date_range_days", 30)},
            ),
            user_id=ctx.user_id,
            factory_id=ctx.factory_id,
        )
        if isinstance(defect_result, dict) and defect_result.get("status") == "validated":
            defect_data.append(defect_result)

        capa_result = await query_executor_tool_func(
            QueryExecutorInput(
                query_name="capa_overdue",
                params={"line": production_line},
            ),
            user_id=ctx.user_id,
            factory_id=ctx.factory_id,
        )
        if isinstance(capa_result, dict) and capa_result.get("status") == "validated":
            capa_data.append(capa_result)
    except Exception:
        # Graceful degradation when tools/services not wired
        defect_data = [{"note": "SQL tool not yet wired (Phase 7)", "production_line": production_line}]
        capa_data = [{"note": "SQL tool not yet wired (Phase 7)", "production_line": production_line}]

    # ── Collect FMEA context via RAG tool ───────────────────────────
    try:
        from tools.rag_tools.fmea_search import fmea_search_tool_func, FMEASearchInput

        search_query = (
            f"defect {defect_code} on line {production_line}"
            if defect_code
            else f"common defects on line {production_line}"
        )
        fmea_result = await fmea_search_tool_func(
            FMEASearchInput(query=search_query, top_k=5),
            user_id=ctx.user_id,
            factory_id=ctx.factory_id,
        )
        if isinstance(fmea_result, list):
            fmea_context = fmea_result
        elif isinstance(fmea_result, dict):
            fmea_context = [fmea_result]
    except Exception:
        fmea_context = [{"note": "RAG tool not yet wired (Phase 7)"}]

    # ── Collect risk assessment via Alert tool ──────────────────────
    try:
        from tools.alert_tools.risk_assess import risk_assess_tool_func, RiskAssessInput

        risk_result = await risk_assess_tool_func(
            RiskAssessInput(
                defect_count=len(defect_data),
                severity="major",
                line=production_line,
            ),
            user_id=ctx.user_id,
            factory_id=ctx.factory_id,
        )
        if isinstance(risk_result, dict):
            risk_assessment = risk_result
    except Exception:
        risk_assessment = {"note": "Alert tool not yet wired (Phase 7)", "line": production_line}

    return {
        "defect_data": defect_data,
        "capa_data": capa_data,
        "fmea_context": fmea_context,
        "risk_assessment": risk_assessment,
    }


async def generate_outline_node(state: ReportState, config: RunnableConfig) -> dict:
    """使用 LLM 生成报告的结构化大纲（章节列表）。

    根据报告类型和已收集的数据摘要，通过 LLM 生成逻辑合理的章节结构。

    Args:
        state: 报告工作流状态，包含报告类型和已收集的数据。
        config: LangGraph 运行配置，包含 llm_service 和 model_router。

    Returns:
        包含 sections（章节列表）和 model_used 的字典。
    """
    llm = config["configurable"]["llm_service"]
    router = config["configurable"]["model_router"]

    report_type = state.get("report_type", "daily_brief")

    target: ModelTarget = router.route("report.generate")

    # Summarize collected data for the prompt
    data_summary = {
        "defect_data_count": len(state.get("defect_data", [])),
        "capa_data_count": len(state.get("capa_data", [])),
        "fmea_entries": len(state.get("fmea_context", [])),
        "risk_level": state.get("risk_assessment", {}).get("risk_level", "unknown"),
    }

    prompt = REPORT_OUTLINE_PROMPT.format(
        report_type=report_type,
        defect_code=state.get("defect_code", "N/A"),
        production_line=state.get("production_line", "N/A"),
        date_range_days=state.get("date_range_days", 30),
        data_summary=json.dumps(data_summary, indent=2),
    )

    response = await llm.chat(
        model=target.model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=target.max_tokens,
    )

    # Parse the JSON array from the LLM response
    try:
        # Strip markdown code fences if present
        cleaned = response.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Remove first and last ``` fences
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned = "\n".join(lines)

        sections = json.loads(cleaned)
        if not isinstance(sections, list):
            sections = []
    except (json.JSONDecodeError, Exception):
        # Fallback outline if LLM response cannot be parsed
        sections = _fallback_outline(report_type)

    return {
        "sections": sections,
        "model_used": target.model,
    }


async def generate_sections_node(state: ReportState, config: RunnableConfig) -> dict:
    """使用相应的提示词模板为报告的每个章节生成内容。

    遍历大纲中的每个章节，根据报告类型选择对应的提示词模板，
    通过 LLM 填充每个章节的专业内容。

    Args:
        state: 报告工作流状态，包含所有已收集的数据和章节大纲。
        config: LangGraph 运行配置，包含 llm_service 和 model_router。

    Returns:
        包含 sections（已填充内容的章节列表）的字典。
    """
    llm = config["configurable"]["llm_service"]
    router = config["configurable"]["model_router"]

    report_type = state.get("report_type", "daily_brief")
    target: ModelTarget = router.route("report.generate")
    prompt_template = PROMPT_MAP.get(report_type, PROMPT_MAP["daily_brief"])

    sections = state.get("sections", [])
    if not sections:
        sections = _fallback_outline(report_type)

    filled_sections: list[dict] = []

    for section in sections:
        heading = section.get("heading", "Untitled")
        purpose = section.get("purpose", "")

        prompt = prompt_template.format(
            defect_code=state.get("defect_code", "N/A"),
            production_line=state.get("production_line", "N/A"),
            date_range_days=state.get("date_range_days", 30),
            batch_number=state.get("batch_number", "N/A"),
            defect_data=json.dumps(state.get("defect_data", []), indent=2, default=str),
            capa_data=json.dumps(state.get("capa_data", []), indent=2, default=str),
            fmea_context=json.dumps(state.get("fmea_context", []), indent=2, default=str),
            risk_assessment=json.dumps(state.get("risk_assessment", {}), indent=2, default=str),
            section_heading=heading,
            section_purpose=purpose,
        )

        content = await llm.chat(
            model=target.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=target.max_tokens,
        )

        filled_sections.append({"heading": heading, "content": content.strip()})

    return {"sections": filled_sections}


async def assemble_report_node(state: ReportState, config: RunnableConfig) -> dict:
    """组装最终报告并添加元数据。

    根据报告类型确定标题，汇总所有章节和元数据信息。

    Args:
        state: 报告工作流状态，包含所有已生成的章节和元数据。
        config: LangGraph 运行配置。

    Returns:
        包含 report_title、model_used 和 error 的字典。
    """
    report_type = state.get("report_type", "daily_brief")
    sections = state.get("sections", [])

    # Determine the report title
    title_map = {
        "8d": "8D Corrective Action Report",
        "scar": "Supplier Corrective Action Request (SCAR)",
        "mrb": "Material Review Board (MRB) Report",
        "daily_brief": "Daily Quality Brief",
    }
    report_title = title_map.get(report_type, "Quality Report")

    return {
        "report_title": report_title,
        "model_used": state.get("model_used", "unknown"),
        "error": state.get("error"),
    }


# ── Fallback outlines per report type ───────────────────────────────────


def _fallback_outline(report_type: str) -> list[dict]:
    """当 LLM 大纲生成失败时，返回该报告类型的合理默认大纲。

    Args:
        report_type: 报告类型（"8d"、"scar"、"mrb"、"daily_brief"）。

    Returns:
        包含 heading 和 purpose 的章节字典列表。
    """
    outlines = {
        "8d": [
            {"heading": "D0 — Plan", "purpose": "Define the 8D scope and plan"},
            {"heading": "D1 — Team", "purpose": "Identify cross-functional team members"},
            {"heading": "D2 — Problem Description", "purpose": "Describe the problem in detail"},
            {"heading": "D3 — Interim Containment", "purpose": "Temporary actions to protect the customer"},
            {"heading": "D4 — Root Cause Analysis", "purpose": "Identify root causes using structured methods"},
            {"heading": "D5 — Permanent Corrective Action", "purpose": "Define and verify permanent fixes"},
            {"heading": "D6 — Implementation & Validation", "purpose": "Implement and validate corrective actions"},
            {"heading": "D7 — Prevention", "purpose": "Systemic prevention to avoid recurrence"},
            {"heading": "D8 — Closure & Recognition", "purpose": "Close the 8D and recognise the team"},
        ],
        "scar": [
            {"heading": "Supplier Information", "purpose": "Supplier identification and contact details"},
            {"heading": "Non-Conformance Description", "purpose": "Detailed description of the non-conformance"},
            {"heading": "Root Cause Analysis", "purpose": "Supplier-side root cause investigation"},
            {"heading": "Corrective Action Plan", "purpose": "Supplier's proposed corrective actions with timeline"},
            {"heading": "Verification Method", "purpose": "How effectiveness will be verified"},
            {"heading": "Follow-up & Closure", "purpose": "Review schedule and closure criteria"},
        ],
        "mrb": [
            {"heading": "Material Identification", "purpose": "Part number, revision, supplier, lot details"},
            {"heading": "Non-Conformance Detail", "purpose": "Defect description and specification deviation"},
            {"heading": "Disposition", "purpose": "Use-As-Is, Rework, RTV, or Scrap decision"},
            {"heading": "Technical Justification", "purpose": "Engineering rationale for disposition"},
            {"heading": "Risk Assessment", "purpose": "Fit, form, and function impact analysis"},
            {"heading": "Approvals", "purpose": "Board member sign-off status"},
        ],
        "daily_brief": [
            {"heading": "Executive Summary", "purpose": "One-paragraph quality status overview"},
            {"heading": "Yield Summary", "purpose": "Key yield metrics with trend comparison"},
            {"heading": "Top Defects", "purpose": "Pareto of top defects with counts and severity"},
            {"heading": "CAPA Status", "purpose": "Open, overdue, and recently closed CAPAs"},
            {"heading": "Risk Alerts", "purpose": "Active quality alerts and their status"},
            {"heading": "Action Items", "purpose": "Recommendations for the next 24 hours"},
        ],
    }
    return outlines.get(report_type, outlines["daily_brief"])


# ── Graph builder ───────────────────────────────────────────────────────


def build_report_graph() -> StateGraph:
    """构建 4 节点报告生成工作流图。

    工作流: collect_data -> generate_outline -> generate_sections -> assemble_report -> END

    Returns:
        已配置但未编译的 StateGraph 实例。
    """
    graph = StateGraph(ReportState)

    graph.add_node("collect_data", collect_data_node)
    graph.add_node("generate_outline", generate_outline_node)
    graph.add_node("generate_sections", generate_sections_node)
    graph.add_node("assemble_report", assemble_report_node)

    graph.set_entry_point("collect_data")
    graph.add_edge("collect_data", "generate_outline")
    graph.add_edge("generate_outline", "generate_sections")
    graph.add_edge("generate_sections", "assemble_report")
    graph.add_edge("assemble_report", END)

    return graph
