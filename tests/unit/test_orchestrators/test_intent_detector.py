"""tests/unit/test_orchestrators/test_intent_detector.py — Tests for intent detection"""

import json
import pytest

from orchestrators.copilot_orchestrator.intent_detector import DetectedIntent, detect_intent


# ---------------------------------------------------------------------------
# Mock LLM service — returns a pre-configured response string
# ---------------------------------------------------------------------------


class MockLLMService:
    """Mock LLM that returns a pre-set JSON string for intent detection."""

    def __init__(self, response: str | None = None):
        self.response = response
        self.last_messages = None

    async def chat(self, model: str, messages: list[dict], **kwargs) -> str:
        self.last_messages = messages
        if self.response is not None:
            return self.response
        # Default: general QA
        return json.dumps({"intent": "general_qa", "confidence": 0.8})

    @property
    def chat_called(self) -> bool:
        return self.last_messages is not None


# ---------------------------------------------------------------------------
# DetectedIntent model tests
# ---------------------------------------------------------------------------


class TestDetectedIntent:
    """Tests for the DetectedIntent Pydantic model."""

    def test_parse_valid_json_intent(self):
        """A valid JSON payload should parse into DetectedIntent successfully."""
        data = {
            "intent": "sql_query",
            "query_name": "defect_count_by_line",
            "params": {"line": "SMT-1", "date_from": "2026-01-01"},
            "agent_name": None,
            "confidence": 0.95,
        }
        result = DetectedIntent(**data)
        assert result.intent == "sql_query"
        assert result.query_name == "defect_count_by_line"
        assert result.params == {"line": "SMT-1", "date_from": "2026-01-01"}
        assert result.agent_name is None
        assert result.confidence == 0.95

    def test_default_values(self):
        """Default fields on DetectedIntent should have correct values."""
        result = DetectedIntent(intent="general_qa")
        assert result.intent == "general_qa"
        assert result.confidence == 0.5
        assert result.query_name is None
        assert result.agent_name is None
        assert result.params is None

    def test_detected_intent_fields(self):
        """All fields on DetectedIntent should have correct defaults and types."""
        result = DetectedIntent(intent="agent_task", agent_name="rca", confidence=0.9)
        assert result.intent == "agent_task"
        assert result.agent_name == "rca"
        assert result.confidence == 0.9
        assert result.query_name is None
        assert result.params is None

    def test_sql_query_intent_with_query_name(self):
        """SQL query intent should accept query_name and params."""
        result = DetectedIntent(
            intent="sql_query",
            query_name="defect_trend_weekly",
            params={"weeks": 4},
            confidence=0.85,
        )
        assert result.intent == "sql_query"
        assert result.query_name == "defect_trend_weekly"
        assert result.params == {"weeks": 4}

    def test_confidence_bounds(self):
        """Confidence outside [0, 1] should raise a validation error."""
        with pytest.raises(Exception):
            DetectedIntent(intent="general_qa", confidence=1.5)

        with pytest.raises(Exception):
            DetectedIntent(intent="general_qa", confidence=-0.1)

    def test_invalid_intent_literal(self):
        """An unknown intent string should raise a validation error."""
        # The Literal restricts values; Pydantic will reject others.
        with pytest.raises(Exception):
            DetectedIntent(intent="invalid_intent_name")


# ---------------------------------------------------------------------------
# detect_intent function tests
# ---------------------------------------------------------------------------


class TestDetectIntentFunction:
    """Tests for the async detect_intent() function."""

    @pytest.mark.asyncio
    async def test_returns_detected_intent_on_valid_response(self):
        """Valid JSON from LLM should produce the correct DetectedIntent."""
        llm = MockLLMService(
            response=json.dumps({
                "intent": "rag_search",
                "confidence": 0.9,
            })
        )
        result = await detect_intent(
            user_message="What is the SOP for solder paste inspection?",
            user_roles=["pqe"],
            llm_service=llm,
        )
        assert isinstance(result, DetectedIntent)
        assert result.intent == "rag_search"
        assert result.confidence == 0.9
        assert llm.chat_called

    @pytest.mark.asyncio
    async def test_fallback_on_llm_error(self):
        """When the LLM call raises an exception, fall back to general_qa."""
        class FailingLLM:
            async def chat(self, model, messages, **kwargs):
                raise RuntimeError("LLM unavailable")

        result = await detect_intent(
            user_message="What is the defect rate?",
            user_roles=["viewer"],
            llm_service=FailingLLM(),
        )
        assert result.intent == "general_qa"
        assert result.confidence == 0.1

    @pytest.mark.asyncio
    async def test_fallback_on_invalid_json_response(self):
        """Non-JSON response from LLM should fall back to general_qa."""
        llm = MockLLMService(response="I think this is a general question, not a query.")
        result = await detect_intent(
            user_message="Hello, what can you do?",
            user_roles=["admin"],
            llm_service=llm,
        )
        assert result.intent == "general_qa"
        assert result.confidence == 0.3

    @pytest.mark.asyncio
    async def test_agent_task_intent_with_agent_name(self):
        """Agent task intent should carry the agent_name field."""
        llm = MockLLMService(
            response=json.dumps({
                "intent": "agent_task",
                "agent_name": "rca",
                "confidence": 0.92,
            })
        )
        result = await detect_intent(
            user_message="Find root cause of bridging defects on SMT line 3",
            user_roles=["quality_supervisor"],
            llm_service=llm,
        )
        assert result.intent == "agent_task"
        assert result.agent_name == "rca"
        assert result.confidence == 0.92

    @pytest.mark.asyncio
    async def test_clarification_intent(self):
        """Vague messages should be classified as clarification."""
        llm = MockLLMService(
            response=json.dumps({
                "intent": "clarification",
                "confidence": 0.6,
            })
        )
        result = await detect_intent(
            user_message="defects",
            user_roles=["operator"],
            llm_service=llm,
        )
        assert result.intent == "clarification"
        assert result.confidence == 0.6

    @pytest.mark.asyncio
    async def test_handles_markdown_json_fence(self):
        """LLM outputs wrapped in ```json fences should be parsed correctly."""
        llm = MockLLMService(
            response='```json\n{"intent": "sql_query", "query_name": "defect_count_by_line", "confidence": 0.88}\n```'
        )
        result = await detect_intent(
            user_message="How many defects on line SMT-1?",
            user_roles=["pqe"],
            llm_service=llm,
        )
        assert result.intent == "sql_query"
        assert result.query_name == "defect_count_by_line"

    @pytest.mark.asyncio
    async def test_cypher_query_intent(self):
        """Cypher query intent should be detected for graph questions."""
        llm = MockLLMService(
            response=json.dumps({
                "intent": "cypher_query",
                "query_name": "trace_batch_materials",
                "params": {"batch_id": "B2026-001"},
                "confidence": 0.82,
            })
        )
        result = await detect_intent(
            user_message="Trace all materials for batch B2026-001",
            user_roles=["sqe"],
            llm_service=llm,
        )
        assert result.intent == "cypher_query"
        assert result.query_name == "trace_batch_materials"
        assert result.params == {"batch_id": "B2026-001"}
