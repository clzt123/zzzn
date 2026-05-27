"""orchestrators/rca_orchestrator/graph.py — RCA workflow graph with 4 nodes"""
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
    """Normalize defect code and symptom into standardized defect type using LLM."""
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
    """Parallel context retrieval from Graph, RAG, SQL, and MES sources."""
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
    """5-Why deep reasoning using the reasoning model."""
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
    """Synthesize structured output from reasoning result into RCAAnalyzeResponse schema."""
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
    """Return an already-resolved empty future for conditional parallel awaits."""
    return asyncio.ensure_future(asyncio.sleep(0, result=[]))


def build_rca_graph() -> StateGraph:
    """Build the RCA workflow graph.

    Pipeline: normalize -> retrieve_context -> reasoning -> synthesize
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
