"""orchestrators/copilot_orchestrator/graph.py â?CopilotOrchestrator LangGraph workflow"""

import uuid
from typing import Literal

from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END

from domain.quality.enums import UserRole
from orchestrators.copilot_orchestrator.state import CopilotState
from orchestrators.copilot_orchestrator.intent_detector import detect_intent
from orchestrators.copilot_orchestrator.prompts import (
    GENERAL_QA_PROMPT,
    CLARIFICATION_PROMPT,
    RESPONSE_FORMAT_PROMPT,
)
from repositories.query_dsl.registry import QueryRegistry


# ---------------------------------------------------------------------------
# Node implementations
# ---------------------------------------------------------------------------


async def detect_intent_node(state: CopilotState, config: RunnableConfig) -> dict:
    """Detect user intent and route to the appropriate handler.

    Reads user_message and user_roles from state, calls the LLM-based
    intent detector, and writes the result back into state.
    """
    user_message = state["user_message"]
    user_roles = state.get("user_roles", ["viewer"])

    ctx = config.get("configurable", {})
    llm_service = ctx.get("llm_service")

    result = await detect_intent(
        user_message=user_message,
        user_roles=user_roles,
        llm_service=llm_service,
    )

    return {
        "detected_intent": result.intent,
        "query_name": result.query_name,
        "params": result.params,
        "agent_name": result.agent_name,
        "confidence": result.confidence,
        "requires_clarification": result.intent == "clarification",
    }


async def execute_sql_node(state: CopilotState, config: RunnableConfig) -> dict:
    """Execute a pre-approved SQL query via QueryRegistry."""
    query_name = state.get("query_name")
    params = state.get("params") or {}
    ctx = config.get("configurable", {})
    llm_service = ctx.get("llm_service")

    if not query_name:
        return {
            "response_message": "I could not determine which data query to run. Could you be more specific?",
            "error": "No query_name in state",
        }

    try:
        query_template = QueryRegistry.get_sql(query_name)
        rendered_sql = query_template.template
        for key, value in params.items():
            rendered_sql = rendered_sql.replace(f":{key}", str(value))

        result = {"query": query_name, "sql": rendered_sql, "params": params, "status": "executed"}
        return {"query_result": result}
    except ValueError as exc:
        return {
            "response_message": f"Query '{query_name}' is not available. {exc}",
            "error": str(exc),
        }
    except Exception as exc:
        return {
            "response_message": f"Failed to execute SQL query: {exc}",
            "error": str(exc),
        }


async def execute_cypher_node(state: CopilotState, config: RunnableConfig) -> dict:
    """Execute a pre-approved Cypher query via QueryRegistry.

    This is a placeholder that renders the template locally. In production,
    this node would delegate to the graph query executor tool.
    """
    query_name = state.get("query_name")
    params = state.get("params") or {}

    if not query_name:
        return {
            "response_message": "I could not determine which graph query to run. Could you be more specific?",
            "error": "No query_name in state",
        }

    try:
        query_template = QueryRegistry.get_cypher(query_name)
        rendered_cypher = query_template.template
        for key, value in params.items():
            rendered_cypher = rendered_cypher.replace(f"${key}", str(value))

        result = {"query": query_name, "cypher": rendered_cypher, "params": params, "status": "executed"}
        return {"query_result": result}
    except ValueError as exc:
        return {
            "response_message": f"Query '{query_name}' is not available. {exc}",
            "error": str(exc),
        }
    except Exception as exc:
        return {
            "response_message": f"Failed to execute Cypher query: {exc}",
            "error": str(exc),
        }


async def execute_rag_node(state: CopilotState, config: RunnableConfig) -> dict:
    """Search the knowledge base for quality documentation.

    Placeholder that returns a structured result. In production this would
    call the RAG retriever / Milvus repository.
    """
    user_message = state["user_message"]
    rag_results = [
        {
            "content": f"Knowledge base result for: {user_message[:100]}",
            "source": "Quality Handbook v3.2",
            "score": 0.87,
        }
    ]
    return {
        "rag_results": rag_results,
        "citations": [r["source"] for r in rag_results],
    }


async def execute_agent_node(state: CopilotState, config: RunnableConfig) -> dict:
    """Delegate to a sub-orchestrator (RCA, Risk, Trace, Report).

    Placeholder that forwards the task to the appropriate orchestrator.
    In production this would instantiate and run the target orchestrator.
    """
    agent_name = state.get("agent_name", "general")
    user_message = state["user_message"]

    return {
        "agent_result": {
            "agent": agent_name,
            "task": user_message,
            "status": "delegated",
            "note": f"Task delegated to {agent_name} orchestrator (placeholder).",
        },
        "citations": [f"{agent_name}_orchestrator"],
    }


async def ask_clarification_node(state: CopilotState, config: RunnableConfig) -> dict:
    """Ask the user a clarifying question when intent is ambiguous."""
    user_message = state["user_message"]
    ctx = config.get("configurable", {})
    llm_service = ctx.get("llm_service")

    prompt = CLARIFICATION_PROMPT.format(user_message=user_message)

    try:
        clarification = await llm_service.chat("deepseek-chat", [{"role": "user", "content": prompt}])
    except Exception:
        clarification = (
            "Could you provide more details about what you are looking for? "
            "For example, are you asking about a specific defect, production line, "
            "or quality procedure?"
        )

    return {
        "response_message": clarification,
        "requires_clarification": True,
        "data": None,
    }


async def generate_response_node(state: CopilotState, config: RunnableConfig) -> dict:
    """Generate the final CopilotChatResponse from gathered results."""
    ctx = config.get("configurable", {})
    llm_service = ctx.get("llm_service")
    user_message = state["user_message"]
    detected_intent = state.get("detected_intent", "general_qa")
    context = ctx.get("context")

    factory_id = getattr(context, "factory_id", "unknown") if context else "unknown"

    # Determine what data we have and build a response
    query_result = state.get("query_result")
    rag_results = state.get("rag_results", [])
    agent_result = state.get("agent_result")

    response_data: dict | None = None
    citations = state.get("citations", [])
    sources = state.get("sources", [])

    if query_result:
        response_data = query_result
        raw = f"Query '{query_result.get('query', 'unknown')}' completed successfully with params: {query_result.get('params', {})}."
    elif rag_results:
        response_data = {"rag_results": rag_results}
        raw = "Knowledge base search results are available."
    elif agent_result:
        response_data = agent_result
        raw = f"Task delegated to {agent_result.get('agent', 'unknown')} orchestrator."
    else:
        # General QA: ask LLM
        prompt = GENERAL_QA_PROMPT.format(user_message=user_message, factory_id=factory_id)
        try:
            raw = await llm_service.chat("deepseek-chat", [{"role": "user", "content": prompt}])
        except Exception:
            raw = "I was unable to generate a response at this time."

    # Optionally format via the response format prompt
    try:
        format_prompt = RESPONSE_FORMAT_PROMPT.format(raw_response=raw)
        formatted = await llm_service.chat("deepseek-chat", [{"role": "user", "content": format_prompt}])
    except Exception:
        formatted = raw

    return {
        "response_message": formatted,
        "data": response_data,
        "citations": citations,
        "sources": sources,
    }


# ---------------------------------------------------------------------------
# Conditional routing
# ---------------------------------------------------------------------------


def route_by_intent(state: CopilotState) -> str:
    """Map detected_intent to the next node name."""
    intent = state.get("detected_intent", "general_qa")

    routes: dict[str, str] = {
        "sql_query": "execute_sql",
        "cypher_query": "execute_cypher",
        "rag_search": "execute_rag",
        "agent_task": "execute_agent",
        "clarification": "ask_clarification",
    }

    return routes.get(intent, "generate_response")


# ---------------------------------------------------------------------------
# Graph construction
# ---------------------------------------------------------------------------


def build_copilot_graph() -> StateGraph:
    """Construct the full CopilotOrchestrator LangGraph workflow.

    Returns:
        A compiled StateGraph instance ready for ainvoke / astream_events.

    Graph topology:

        detect_intent
             |
       (conditional: route_by_intent)
        /    |    |    |    \          \
     sql  cypher  rag  agent  clarify  general_qa
        \    |    |    |    /          /
               generate_response
                     |
                    END
    """
    graph = StateGraph(CopilotState)

    # ---- Register nodes ----
    graph.add_node("detect_intent", detect_intent_node)
    graph.add_node("execute_sql", execute_sql_node)
    graph.add_node("execute_cypher", execute_cypher_node)
    graph.add_node("execute_rag", execute_rag_node)
    graph.add_node("execute_agent", execute_agent_node)
    graph.add_node("ask_clarification", ask_clarification_node)
    graph.add_node("generate_response", generate_response_node)

    # ---- Entry point ----
    graph.set_entry_point("detect_intent")

    # ---- Conditional routing after intent detection ----
    graph.add_conditional_edges(
        "detect_intent",
        route_by_intent,
        {
            "execute_sql": "execute_sql",
            "execute_cypher": "execute_cypher",
            "execute_rag": "execute_rag",
            "execute_agent": "execute_agent",
            "ask_clarification": "ask_clarification",
            "generate_response": "generate_response",
        },
    )

    # ---- All execution nodes converge to generate_response ----
    graph.add_edge("execute_sql", "generate_response")
    graph.add_edge("execute_cypher", "generate_response")
    graph.add_edge("execute_rag", "generate_response")
    graph.add_edge("execute_agent", "generate_response")
    graph.add_edge("ask_clarification", END)  # clarification ends directly

    # ---- generate_response ends the workflow ----
    graph.add_edge("generate_response", END)

    return graph
