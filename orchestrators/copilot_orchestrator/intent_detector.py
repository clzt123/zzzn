"""意图检测与查询路由模块。

通过 LLM 分析用户消息，识别意图类型（SQL 查询、Cypher 图查询、RAG 搜索、
代理任务、通用问答或澄清追问），并提取相关参数和查询名称。
"""

import json
import logging

from pydantic import BaseModel, Field
from typing import Literal

from domain.quality.enums import UserRole
from repositories.query_dsl.registry import QueryRegistry
from tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


class DetectedIntent(BaseModel):
    """LLM 意图检测器生成的结构化意图检测结果。

    Attributes:
        intent: 检测到的意图类型（sql_query / cypher_query / rag_search / agent_task / general_qa / clarification）。
        query_name: 匹配到的查询名称，非查询类意图时为 None。
        params: 从用户消息中提取的参数，如日期、缺陷类型、批次 ID 等。
        agent_name: 代理任务类型，如 "rca"、"risk"、"trace"、"report"。
        confidence: 意图检测的置信度，取值范围 0.0-1.0。
    """

    intent: Literal["sql_query", "cypher_query", "rag_search", "agent_task", "general_qa", "clarification"]
    query_name: str | None = None
    params: dict | None = None
    agent_name: str | None = None  # "rca", "risk", "trace", "report"
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


async def detect_intent(
    user_message: str,
    user_roles: list[str],
    llm_service,
) -> DetectedIntent:
    """使用 LLM 检测用户意图并路由到适当的处理器。

    根据用户的角色权限，收集可用的 SQL 查询、Cypher 查询和工具列表，
    构建提示词发送给 LLM，解析返回的 JSON 结果生成 DetectedIntent。

    Args:
        user_message: 用户的原始消息文本。
        user_roles: 用户角色字符串列表（如 ["admin", "pqe"]），用于权限范围控制。
        llm_service: LLMService 实例，需具备 ``chat(model, messages)`` 异步方法。

    Returns:
        DetectedIntent 对象，包含分类后的意图类型、可选查询/代理名称、
        提取的参数和置信度分数。如果 LLM 调用失败或 JSON 解析失败，
        则返回 intent="general_qa" 且置信度较低的默认结果。
    """
    # Gather available queries and tools for the LLM prompt
    sql_queries = QueryRegistry.list_sql_for_llm(user_roles)
    cypher_queries = QueryRegistry.list_cypher_for_llm(user_roles)

    # Convert role strings to UserRole enum for ToolRegistry
    try:
        role_enums = [UserRole(r) for r in user_roles]
    except ValueError:
        role_enums = [UserRole.VIEWER]
    tool_list = ToolRegistry.list_for_llm(role_enums)

    # Build prompt
    sql_desc = "\n".join(
        f"    - {q['name']}: {q['description']}" for q in sql_queries
    ) if sql_queries else "    (no SQL queries available for your roles)"

    cypher_desc = "\n".join(
        f"    - {q['name']}: {q['description']}" for q in cypher_queries
    ) if cypher_queries else "    (no Cypher queries available for your roles)"

    tool_desc = "\n".join(
        f"    - {t['name']}: {t['description']}" for t in tool_list
    ) if tool_list else "    (no tools available for your roles)"

    prompt = f"""Analyze the user's intent from the following message. Choose exactly one intent.

User message: "{user_message}"

AVAILABLE INTENTS:

1. sql_query - User wants structured data / statistics from the database.
   Available SQL queries:
{sql_desc}

2. cypher_query - User wants graph / trace analysis.
   Available Cypher queries:
{cypher_desc}

3. rag_search - User wants process knowledge, SOP, FMEA, or quality documentation.
   Available RAG tools:
{tool_desc}

4. agent_task - User wants complex analysis:
   - "rca" - root cause analysis of a defect
   - "risk" - risk assessment for a production line
   - "trace" - batch / material traceability
   - "report" - generate quality reports (8D, SCAR, daily brief)

5. general_qa - Simple questions, definitions, or general quality knowledge.

6. clarification - The message is too vague; need more details.

RULES:
- Map the user message to the BEST available SQL/Cypher query by name if applicable.
- Extract any parameters mentioned in the user message (dates, defect types, batch IDs, etc.) into the "params" dict.
- If the user asks for root cause, use agent_task with agent_name="rca".
- If the user asks about risk or alerts, use agent_task with agent_name="risk".
- If the user asks for traceability, use agent_task with agent_name="trace".
- If the user asks for a report or summary, use agent_task with agent_name="report".

Return ONLY a single JSON object (no explanation, no markdown fences) with these fields:
{{"intent": "...", "query_name": null, "params": {{}}, "agent_name": null, "confidence": 0.0}}
"""

    try:
        response = await llm_service.chat("deepseek-chat", [{"role": "user", "content": prompt}])
    except Exception as exc:
        logger.error("LLM call failed during intent detection: %s", exc)
        return DetectedIntent(intent="general_qa", confidence=0.1)

    # Parse the JSON response
    try:
        # Strip any markdown code fences that the LLM might have wrapped around the JSON
        cleaned = response.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Remove first and last line if they are fences
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned = "\n".join(lines)

        data = json.loads(cleaned)
        return DetectedIntent(**data)

    except (json.JSONDecodeError, Exception) as exc:
        logger.warning(
            "Failed to parse intent detection JSON: %s. Raw response: %.200s",
            exc, response if 'response' in dir() else "<no response>",
        )
        return DetectedIntent(intent="general_qa", confidence=0.3)
