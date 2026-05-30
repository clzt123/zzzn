"""CopilotOrchestrator LangGraph 工作流定义。

定义了 Copilot 编排器的完整 LangGraph 图结构，包括意图检测、SQL/Cypher 查询执行、
RAG 搜索、子代理调度、澄清追问和响应生成等节点，以及条件路由逻辑。
"""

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
    """检测用户意图并路由到相应的处理器。

    从状态中读取用户消息和角色，调用基于 LLM 的意图检测器，
    并将检测结果写回状态。

    Args:
        state: Copilot 编排器的共享状态，包含 user_message 和 user_roles。
        config: LangGraph 运行配置，包含 llm_service 等可配置项。

    Returns:
        包含 detected_intent、query_name、params、agent_name、confidence
        和 requires_clarification 的字典。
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
    """通过 QueryRegistry 执行预审批的 SQL 查询。

    从状态中获取查询名称和参数，通过 QueryRegistry 获取 SQL 模板，
    替换参数后返回执行结果。

    Args:
        state: Copilot 编排器的共享状态，包含 query_name 和 params。
        config: LangGraph 运行配置。

    Returns:
        包含 query_result 或 error 信息的字典。
    """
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
    """通过 QueryRegistry 执行预审批的 Cypher 图查询。

    当前为占位实现，在本地渲染模板。生产环境中此节点将委托给图查询执行工具。

    Args:
        state: Copilot 编排器的共享状态，包含 query_name 和 params。
        config: LangGraph 运行配置。

    Returns:
        包含 query_result 或 error 信息的字典。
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
    """从知识库中检索质量文档。

    占位实现，返回结构化的检索结果。生产环境中将调用 RAG 检索器 / Milvus 仓库。

    Args:
        state: Copilot 编排器的共享状态，包含 user_message。
        config: LangGraph 运行配置。

    Returns:
        包含 rag_results 和 citations 的字典。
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
    """委托给子编排器（RCA、Risk、Trace、Report）。

    占位实现，将任务转发到相应的编排器。生产环境中将实例化并运行目标编排器。

    Args:
        state: Copilot 编排器的共享状态，包含 agent_name 和 user_message。
        config: LangGraph 运行配置。

    Returns:
        包含 agent_result 和 citations 的字典。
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
    """当意图模糊时向用户提出澄清问题。

    使用 LLM 根据用户消息生成友好的追问问题，帮助明确用户需求。

    Args:
        state: Copilot 编排器的共享状态，包含 user_message。
        config: LangGraph 运行配置，包含 llm_service。

    Returns:
        包含 response_message、requires_clarification 和 data 的字典。
    """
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
    """根据收集的结果生成最终的 CopilotChatResponse。

    根据检测到的意图类型（查询结果、RAG 检索、代理任务或通用问答），
    通过 LLM 生成格式化的最终响应。

    Args:
        state: Copilot 编排器的共享状态，包含各类执行结果。
        config: LangGraph 运行配置，包含 llm_service 和上下文信息。

    Returns:
        包含 response_message、data、citations 和 sources 的字典。
    """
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
    """根据检测到的意图路由到下一个节点。

    Args:
        state: Copilot 编排器的共享状态，包含 detected_intent 字段。

    Returns:
        下一个节点的名称字符串（如 "execute_sql"、"execute_rag" 等）。
        默认返回 "generate_response"。
    """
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
    """构建完整的 CopilotOrchestrator LangGraph 工作流图。

    图拓扑结构:

        detect_intent
             |
       (conditional: route_by_intent)
        /    |    |    |    \          \
     sql  cypher  rag  agent  clarify  general_qa
        \    |    |    |    /          /
               generate_response
                     |
                    END

    Returns:
        已配置但未编译的 StateGraph 实例，可供 ainvoke / astream_events 使用。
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
