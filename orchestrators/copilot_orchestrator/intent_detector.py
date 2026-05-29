"""orchestrators/copilot_orchestrator/intent_detector.py â?Intent detection and query routing"""

import json
import logging

from pydantic import BaseModel, Field
from typing import Literal

from domain.quality.enums import UserRole
from repositories.query_dsl.registry import QueryRegistry
from tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


class DetectedIntent(BaseModel):
    """Structured intent detection result produced by the LLM intent detector."""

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
    """Use LLM to detect user intent and route to the appropriate handler.

    Args:
        user_message: The raw message from the user.
        user_roles: List of role strings (e.g. ["admin", "pqe"]) for permission scoping.
        llm_service: LLMService instance with a ``chat(model, messages)`` async method.

    Returns:
        DetectedIntent with the classified intent, optional query/agent name,
        extracted parameters, and confidence score.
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
        f"    â?{q['name']}: {q['description']}" for q in sql_queries
    ) if sql_queries else "    (no SQL queries available for your roles)"

    cypher_desc = "\n".join(
        f"    â?{q['name']}: {q['description']}" for q in cypher_queries
    ) if cypher_queries else "    (no Cypher queries available for your roles)"

    tool_desc = "\n".join(
        f"    â?{t['name']}: {t['description']}" for t in tool_list
    ) if tool_list else "    (no tools available for your roles)"

    prompt = f"""Analyze the user's intent from the following message. Choose exactly one intent.

User message: "{user_message}"

AVAILABLE INTENTS:

1. sql_query â?User wants structured data / statistics from the database.
   Available SQL queries:
{sql_desc}

2. cypher_query â?User wants graph / trace analysis.
   Available Cypher queries:
{cypher_desc}

3. rag_search â?User wants process knowledge, SOP, FMEA, or quality documentation.
   Available RAG tools:
{tool_desc}

4. agent_task â?User wants complex analysis:
   â?"rca" â?root cause analysis of a defect
   â?"risk" â?risk assessment for a production line
   â?"trace" â?batch / material traceability
   â?"report" â?generate quality reports (8D, SCAR, daily brief)

5. general_qa â?Simple questions, definitions, or general quality knowledge.

6. clarification â?The message is too vague; need more details.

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
