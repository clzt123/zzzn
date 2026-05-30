"""RCA 根因分析工作流图定义。

定义了 RCA 编排器的完整 LangGraph 工作流，包含四个节点：
缺陷标准化、并行上下文检索、5-Why 深度推理和结构化综合输出。
"""

import asyncio
import json

from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END

from orchestrators.rca_orchestrator.state import RCAState
from orchestrators.rca_orchestrator.prompts import (
    NORMALIZE_PROMPT,
    REASONING_PROMPT,
    SYNTHESIZE_PROMPT,
)
from tools.registry import ToolRegistry


async def normalize_defect_node(state: RCAState, config: RunnableConfig) -> dict:
    """使用 LLM 将缺陷代码和症状标准化为统一的缺陷类别。

    将原始缺陷描述映射到标准化的工业缺陷分类（如 bridging、open_circuit 等），
    并提供置信度和分类推理。

    Args:
        state: RCA 工作流状态，包含 defect_code、symptom 和 station。
        config: LangGraph 运行配置，包含 llm_service。

    Returns:
        包含 normalized_defect 的字典，其中包含 standardized_type、confidence 和 reasoning。
    """
    llm = config["configurable"]["llm_service"]
    prompt = NORMALIZE_PROMPT.format(
        defect_code=state.get("defect_code", ""),
        symptom=state.get("symptom", ""),
        station=state.get("station", "unknown"),
    )
    response = await llm.chat("deepseek-chat", [{"role": "user", "content": prompt}])

    # Parse JSON from LLM response
    try:
        # Try to extract JSON from the response (handle markdown code blocks)
        content = response.strip()
        if content.startswith("```"):
            # Remove markdown code fences
            lines = content.split("\n")
            content = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
        normalized = json.loads(content)
    except (json.JSONDecodeError, ValueError):
        normalized = {
            "standardized_type": "other",
            "confidence": 0.3,
            "reasoning": "Failed to parse LLM response",
        }

    return {"normalized_defect": normalized}


async def retrieve_context_node(state: RCAState, config: RunnableConfig) -> dict:
    """从多个数据源并行检索上下文信息。

    同时从图数据库（相似缺陷 + 设备风险）、RAG 知识库（FMEA）、
    SQL 统计和 MES 系统获取数据，为后续推理提供全面的上下文。

    Args:
        state: RCA 工作流状态，包含缺陷、工位、物料批次、设备等信息。
        config: LangGraph 运行配置，包含 ToolExecutionContext。

    Returns:
        包含 graph_context、rag_context、sql_context 和 mes_context 的字典。
    """
    ctx = config["configurable"]["context"]
    defect_type = state.get("defect_code", "")
    station = state.get("station", "")
    symptom = state.get("symptom", "")
    material_batch = state.get("material_batch", "")
    equipment_id = state.get("equipment_id", "")
    line = state.get("production_line", "")

    # Use the normalized defect type if available for better context retrieval
    normalized = state.get("normalized_defect", {})
    standardized_type = normalized.get("standardized_type", defect_type) if normalized else defect_type

    tasks = []

    # Graph context: similar defects + equipment risk
    if standardized_type and station:
        tasks.append(asyncio.create_task(
            ToolRegistry.execute(
                "graph.similar_defects",
                {"defect_type": standardized_type, "station": station, "limit": 10},
                ctx,
            )
        ))
    else:
        tasks.append(_empty_task())

    # RAG context: FMEA search
    if symptom:
        tasks.append(asyncio.create_task(
            ToolRegistry.execute(
                "rag.fmea_search",
                {"query": symptom, "top_k": 5},
                ctx,
            )
        ))
    else:
        tasks.append(_empty_task())

    # SQL context: defect stats
    if standardized_type and line:
        tasks.append(asyncio.create_task(
            ToolRegistry.execute(
                "sql.query_executor",
                {
                    "query_name": "defect_trend_by_station",
                    "params": {"station": station, "days": 30},
                },
                ctx,
            )
        ))
    else:
        tasks.append(_empty_task())

    # MES context: equipment status + material batch (parallel sub-tasks)
    mes_tasks = []
    if equipment_id:
        mes_tasks.append(asyncio.create_task(
            ToolRegistry.execute(
                "mes.equipment_status",
                {"equipment_code": equipment_id},
                ctx,
            )
        ))
    if material_batch:
        mes_tasks.append(asyncio.create_task(
            ToolRegistry.execute(
                "mes.material_batch_query",
                {"batch_number": material_batch},
                ctx,
            )
        ))

    # Await the three main parallel retrievals
    graph_result, rag_result, sql_result = await asyncio.gather(*tasks)

    # Await MES results (may be empty)
    mes_results = []
    if mes_tasks:
        gathered = await asyncio.gather(*mes_tasks, return_exceptions=True)
        mes_results = [r for r in gathered if not isinstance(r, Exception)]

    return {
        "graph_context": graph_result if isinstance(graph_result, list) else [graph_result] if graph_result else [],
        "rag_context": rag_result if isinstance(rag_result, list) else [rag_result] if rag_result else [],
        "sql_context": sql_result if isinstance(sql_result, list) else [sql_result] if sql_result else [],
        "mes_context": mes_results,
    }


async def reasoning_node(state: RCAState, config: RunnableConfig) -> dict:
    """使用推理模型执行 5-Why 深度根因分析。

    将所有检索到的上下文数据（图数据、RAG、SQL、MES）输入推理模型，
    按 5-Why 方法逐步推断根本原因。

    Args:
        state: RCA 工作流状态，包含所有上下文和缺陷信息。
        config: LangGraph 运行配置，包含 llm_service。

    Returns:
        包含 reasoning_result（LLM 推理文本输出）的字典。
    """
    llm = config["configurable"]["llm_service"]
    prompt = REASONING_PROMPT.format(
        defect_code=state.get("defect_code", ""),
        station=state.get("station", ""),
        symptom=state.get("symptom", ""),
        material_batch=state.get("material_batch", "N/A"),
        equipment_id=state.get("equipment_id", "N/A"),
        production_line=state.get("production_line", "N/A"),
        graph_context=json.dumps(state.get("graph_context", []), ensure_ascii=False, indent=2),
        rag_context=json.dumps(state.get("rag_context", []), ensure_ascii=False, indent=2),
        sql_context=json.dumps(state.get("sql_context", []), ensure_ascii=False, indent=2),
        mes_context=json.dumps(state.get("mes_context", []), ensure_ascii=False, indent=2),
    )
    response = await llm.chat(
        "deepseek-reasoner",
        [
            {
                "role": "system",
                "content": "You are a senior process quality engineer performing 5-Why root cause analysis. Be thorough and evidence-based.",
            },
            {"role": "user", "content": prompt},
        ],
    )
    return {"reasoning_result": response}


async def synthesize_node(state: RCAState, config: RunnableConfig) -> dict:
    """将推理结果综合为结构化的 RCAAnalyzeResponse 输出。

    使用 PydanticOutputParser 将 5-Why 推理文本解析为结构化的根因分析报告，
    包含根因列表、置信度、相似案例、CAPA 建议和风险等级。

    Args:
        state: RCA 工作流状态，包含 reasoning_result。
        config: LangGraph 运行配置，包含 llm_service。

    Returns:
        包含 root_causes、confidence、similar_cases、recommended_capa、
        risk_level、citations 和 requires_human_review 的字典。
    """
    from langchain_core.output_parsers import PydanticOutputParser
    from schemas.rca import RCAAnalyzeResponse

    llm = config["configurable"]["llm_service"]

    parser = PydanticOutputParser(pydantic_object=RCAAnalyzeResponse)
    prompt = SYNTHESIZE_PROMPT + "\n\n" + parser.get_format_instructions()

    response = await llm.chat(
        "deepseek-chat",
        [
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": f"Reasoning result:\n{state['reasoning_result']}\n\nSynthesize the final structured output.",
            },
        ],
    )

    try:
        parsed = parser.parse(response)
        return {
            "root_causes": [rc.model_dump() for rc in parsed.root_causes],
            "confidence": parsed.confidence,
            "similar_cases": [sc.model_dump() for sc in parsed.similar_cases],
            "recommended_capa": [rc.model_dump() for rc in parsed.recommended_capa],
            "risk_level": parsed.risk_level,
            "citations": parsed.citations,
            "requires_human_review": parsed.requires_human_review,
        }
    except Exception:
        # Graceful degradation on parse failure — return a safe fallback
        return {
            "root_causes": [
                {
                    "cause": "Parsing failed — see reasoning for details",
                    "evidence": state.get("reasoning_result", "")[:500],
                    "confidence": 0.1,
                }
            ],
            "confidence": 0.1,
            "similar_cases": [],
            "recommended_capa": [],
            "risk_level": "high",
            "citations": [],
            "requires_human_review": True,
        }


def _empty_task():
    """返回一个已完成的空 Future，用于条件并行等待。

    当不需要执行某个检索任务时（例如缺少必要的输入字段），
    返回此空 Future 以保持 asyncio.gather 参数数量一致。

    Returns:
        已解析的空列表的 asyncio.Future。
    """
    return asyncio.ensure_future(asyncio.sleep(0, result=[]))


def build_rca_graph() -> StateGraph:
    """构建 RCA 根因分析工作流图。

    流水线顺序: normalize -> retrieve_context -> reasoning -> synthesize

    Returns:
        已配置但未编译的 StateGraph 实例。
    """
    graph = StateGraph(RCAState)

    graph.add_node("normalize", normalize_defect_node)
    graph.add_node("retrieve_context", retrieve_context_node)
    graph.add_node("reasoning", reasoning_node)
    graph.add_node("synthesize", synthesize_node)

    graph.set_entry_point("normalize")
    graph.add_edge("normalize", "retrieve_context")
    graph.add_edge("retrieve_context", "reasoning")
    graph.add_edge("reasoning", "synthesize")
    graph.add_edge("synthesize", END)

    return graph
