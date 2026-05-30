"""追溯工作流图定义。

3 节点工作流:
  1. trace_graph_node   — 调用 graph.batch_trace 遍历 Neo4j BOM 图
  2. enrich_mes_node    — 通过 MES 工单和物料批次数据丰富信息
  3. analyze_impact_node — LLM 驱动的隔离范围、风险评分和处置措施分析
"""

import json
import logging

from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END

from orchestrators.trace_orchestrator.state import TraceState
from orchestrators.trace_orchestrator.prompts import IMPACT_ANALYSIS_PROMPT
from tools.registry import ToolRegistry, ToolExecutionContext

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Node 1 — Trace batch through Neo4j BOM & production graph
# ---------------------------------------------------------------------------

async def trace_graph_node(state: TraceState, config: RunnableConfig) -> dict:
    """调用 graph.batch_trace 在生产知识图谱中追踪物料批次。

    从状态中提取批次号，通过 ToolRegistry 查询 Neo4j 图数据库，
    填充 traced_nodes、impacted_work_orders、affected_products 和
    related_defects。

    Args:
        state: 追溯工作流状态，包含 batch_number、max_depth 和 include_defects。
        config: LangGraph 运行配置，包含 ToolExecutionContext。

    Returns:
        包含 traced_nodes、impacted_work_orders、affected_products、
        related_defects 和 error 的字典。
    """
    batch_number = state.get("batch_number", "")
    max_depth = state.get("max_depth", 3)
    include_defects = state.get("include_defects", True)
    context: ToolExecutionContext = config["configurable"]["context"]

    logger.info(
        "trace_graph_node: tracing batch=%s, max_depth=%s",
        batch_number,
        max_depth,
    )

    try:
        raw_result = await ToolRegistry.execute(
            "graph.batch_trace",
            {"batch_number": batch_number, "max_depth": max_depth},
            context,
        )
    except Exception as exc:
        error_msg = f"graph.batch_trace failed: {exc}"
        logger.error(error_msg)
        return {
            "traced_nodes": [],
            "impacted_work_orders": [],
            "affected_products": [],
            "related_defects": [],
            "error": error_msg,
        }

    # raw_result is a list of dicts — each dict is a traced node
    traced_nodes = raw_result if isinstance(raw_result, list) else []

    # Extract work orders and product references from traced nodes
    impacted_work_orders = _extract_work_orders(traced_nodes)
    affected_products = _extract_products(traced_nodes)

    # Optionally gather related historical defects
    related_defects: list[dict] = []
    if include_defects:
        try:
            related_defects = await ToolRegistry.execute(
                "graph.similar_defects",
                {"batch_number": batch_number, "limit": 10},
                context,
            )
        except Exception as exc:
            logger.warning("graph.similar_defects unavailable: %s", exc)

    return {
        "traced_nodes": traced_nodes,
        "impacted_work_orders": impacted_work_orders,
        "affected_products": affected_products,
        "related_defects": related_defects if isinstance(related_defects, list) else [],
    }


# ---------------------------------------------------------------------------
# Node 2 — Enrich with MES work order and material batch detail
# ---------------------------------------------------------------------------

async def enrich_mes_node(state: TraceState, config: RunnableConfig) -> dict:
    """查询 MES 获取工单详情和物料批次信息。

    为 trace_graph_node 发现的每个受影响工单调用 mes.work_order_query，
    同时获取原始批次的物料信息。

    Args:
        state: 追溯工作流状态，包含 batch_number 和 impacted_work_orders。
        config: LangGraph 运行配置，包含 ToolExecutionContext。

    Returns:
        包含 mes_work_orders 和 material_info 的字典。
    """
    batch_number = state.get("batch_number", "")
    impacted_wos = state.get("impacted_work_orders", [])
    context: ToolExecutionContext = config["configurable"]["context"]

    logger.info(
        "enrich_mes_node: batch=%s, work_orders=%d",
        batch_number,
        len(impacted_wos),
    )

    # Fetch work order details
    mes_work_orders: list[dict] = []
    for wo_number in impacted_wos:
        try:
            wo_detail = await ToolRegistry.execute(
                "mes.work_order_query",
                {"wo_number": wo_number},
                context,
            )
            if isinstance(wo_detail, dict):
                mes_work_orders.append(wo_detail)
        except Exception as exc:
            logger.warning("mes.work_order_query failed for %s: %s", wo_number, exc)
            mes_work_orders.append({
                "wo_number": wo_number,
                "status": "error",
                "error": str(exc),
            })

    # Fetch material batch information
    material_info: dict = {}
    try:
        material_info = await ToolRegistry.execute(
            "mes.material_batch_query",
            {"batch_number": batch_number},
            context,
        )
    except Exception as exc:
        logger.warning("mes.material_batch_query failed for %s: %s", batch_number, exc)
        material_info = {
            "batch_number": batch_number,
            "status": "error",
            "error": str(exc),
        }

    return {
        "mes_work_orders": mes_work_orders,
        "material_info": material_info if isinstance(material_info, dict) else {},
    }


# ---------------------------------------------------------------------------
# Node 3 — LLM-driven impact analysis
# ---------------------------------------------------------------------------

async def analyze_impact_node(state: TraceState, config: RunnableConfig) -> dict:
    """使用 LLM 分析追溯结果，生成隔离范围、风险评分和建议措施。

    将图遍历结果、MES 数据和历史缺陷上下文输入 LLM，
    生成全面的影响分析报告。

    Args:
        state: 追溯工作流状态，包含所有已收集的追溯数据。
        config: LangGraph 运行配置，包含 llm_service 和 model_router。

    Returns:
        包含 containment_scope、impact_summary、risk_score、
        recommended_actions 和 error 的字典。
    """
    llm_service = config["configurable"]["llm_service"]
    model_router = config["configurable"]["model_router"]

    batch_number = state.get("batch_number", "")
    target = model_router.route("risk.level_assessment")

    prompt = IMPACT_ANALYSIS_PROMPT.format(
        batch_number=batch_number,
        traced_nodes=json.dumps(state.get("traced_nodes", []), default=str),
        impacted_work_orders=json.dumps(state.get("impacted_work_orders", [])),
        affected_products=json.dumps(state.get("affected_products", [])),
        mes_work_orders=json.dumps(state.get("mes_work_orders", []), default=str),
        material_info=json.dumps(state.get("material_info", {}), default=str),
        related_defects=json.dumps(state.get("related_defects", []), default=str),
    )

    logger.info("analyze_impact_node: calling LLM model=%s", target.model)

    try:
        raw = await llm_service.chat(
            target.model,
            [{"role": "user", "content": prompt}],
            max_tokens=target.max_tokens,
        )
        analysis = _parse_llm_json(raw)
    except Exception as exc:
        error_msg = f"LLM analysis failed: {exc}"
        logger.error(error_msg)
        return {
            "containment_scope": "unknown",
            "impact_summary": error_msg,
            "risk_score": 0.5,
            "recommended_actions": [],
            "error": error_msg,
        }

    return {
        "containment_scope": analysis.get("containment_scope", "line"),
        "impact_summary": analysis.get("impact_summary", ""),
        "risk_score": float(analysis.get("risk_score", 0.5)),
        "recommended_actions": analysis.get("recommended_actions", []),
    }


# ---------------------------------------------------------------------------
# Graph construction
# ---------------------------------------------------------------------------

def build_trace_graph() -> StateGraph:
    """构建 3 节点批次追溯 LangGraph 工作流图。

    工作流: trace_graph_node -> enrich_mes_node -> analyze_impact_node -> END

    Returns:
        已配置但未编译的 StateGraph 实例。
    """
    graph = StateGraph(TraceState)

    graph.add_node("trace_graph", trace_graph_node)
    graph.add_node("enrich_mes", enrich_mes_node)
    graph.add_node("analyze_impact", analyze_impact_node)

    graph.set_entry_point("trace_graph")
    graph.add_edge("trace_graph", "enrich_mes")
    graph.add_edge("enrich_mes", "analyze_impact")
    graph.add_edge("analyze_impact", END)

    return graph


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_work_orders(traced_nodes: list[dict]) -> list[str]:
    """从追溯的图节点中提取唯一的工单标识符。

    Args:
        traced_nodes: 图遍历返回的节点列表。

    Returns:
        去重后的工单号列表。
    """
    wo_set: set[str] = set()
    for node in traced_nodes:
        wo = node.get("work_order") or node.get("wo_number") or node.get("wo_id")
        if wo:
            wo_set.add(str(wo))
        # Also check nested records
        for record in node.get("records", []):
            if isinstance(record, dict):
                wo = record.get("work_order") or record.get("wo_number")
                if wo:
                    wo_set.add(str(wo))
    return sorted(wo_set)


def _extract_products(traced_nodes: list[dict]) -> list[str]:
    """从追溯的图节点中提取唯一的产品标识符/零件号。

    Args:
        traced_nodes: 图遍历返回的节点列表。

    Returns:
        去重后的产品/零件号列表。
    """
    product_set: set[str] = set()
    for node in traced_nodes:
        product = (
            node.get("product")
            or node.get("part_number")
            or node.get("product_id")
            or node.get("product_name")
        )
        if product:
            product_set.add(str(product))
        for record in node.get("records", []):
            if isinstance(record, dict):
                p = (
                    record.get("product")
                    or record.get("part_number")
                    or record.get("product_id")
                )
                if p:
                    product_set.add(str(p))
    return sorted(product_set)


def _parse_llm_json(raw_text: str) -> dict:
    """从可能包含 markdown 代码块的 LLM 输出中提取 JSON 对象。

    Args:
        raw_text: LLM 的原始文本输出。

    Returns:
        解析后的 JSON 字典。
    """
    text = raw_text.strip()

    # Strip ```json ... ``` fences if present
    if text.startswith("```"):
        lines = text.splitlines()
        # Remove the opening fence line
        lines = lines[1:] if len(lines) > 1 else lines
        # Remove the closing fence line
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    return json.loads(text)
