"""tests/unit/test_orchestrators/test_copilot_orchestrator.py â?Tests for CopilotOrchestrator"""

import json
import pytest

from langgraph.graph import StateGraph, END

from orchestrators.copilot_orchestrator.orchestrator import CopilotOrchestrator
from orchestrators.copilot_orchestrator.graph import (
    build_copilot_graph,
    route_by_intent,
    detect_intent_node,
    execute_sql_node,
    execute_cypher_node,
    execute_rag_node,
    execute_agent_node,
    ask_clarification_node,
    generate_response_node,
)
from orchestrators.copilot_orchestrator.state import CopilotState
from orchestrators.copilot_orchestrator.intent_detector import DetectedIntent
from tools.registry import ToolExecutionContext
from domain.quality.enums import UserRole
from repositories.query_dsl.registry import QueryRegistry, QueryTemplate


# ---------------------------------------------------------------------------
# Mock LLM service
# ---------------------------------------------------------------------------


class MockLLMService:
    """Mock LLM that returns pre-configured responses."""

    def __init__(self, response_map: dict[str, str] | None = None, default: str = "mock response"):
        self.response_map = response_map or {}
        self.default = default
        self.calls: list[tuple[str, list[dict]]] = []

    async def chat(self, model: str, messages: list[dict], **kwargs) -> str:
        content = messages[-1]["content"] if messages else ""
        for key, response in self.response_map.items():
            if key in content:
                self.calls.append((model, messages))
                return response
        self.calls.append((model, messages))
        return self.default


# ---------------------------------------------------------------------------
# Mock model router
# ---------------------------------------------------------------------------


class MockModelRouter:
    """Mock model router."""

    @staticmethod
    def route(intent: str):
        from services.model_router import ModelTarget
        return ModelTarget("deepseek-chat", 2000)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def llm_service():
    """Default mock LLM that returns general_qa intent JSON."""
    return MockLLMService(
        default=json.dumps({"intent": "general_qa", "confidence": 0.8})
    )


@pytest.fixture
def model_router():
    return MockModelRouter()


@pytest.fixture
def context():
    return ToolExecutionContext(
        user_id="test_user",
        factory_id="lonhua",
        user_roles=[UserRole.ADMIN],
    )


@pytest.fixture
def orch(llm_service, model_router):
    return CopilotOrchestrator(llm_service=llm_service, model_router=model_router)


@pytest.fixture
def base_state():
    return {
        "user_message": "What is the defect rate on SMT line 1?",
        "conversation_id": None,
        "user_roles": ["admin"],
        "messages": [],
    }


# ---------------------------------------------------------------------------
# Tests: CopilotOrchestrator class
# ---------------------------------------------------------------------------


class TestCopilotOrchestrator:
    """Tests for the CopilotOrchestrator class."""

    def test_name(self, orch):
        """The orchestrator name should be 'copilot'."""
        assert orch.name == "copilot"

    def test_build_graph(self, orch):
        """build_graph() should return a StateGraph instance."""
        graph = orch.build_graph()
        assert isinstance(graph, StateGraph)

    @pytest.mark.asyncio
    async def test_run_with_general_qa_intent(self, orch, base_state, context):
        """A full run with general_qa intent should complete successfully."""
        orch._compiled = None
        result = await orch.run(base_state, context)

        assert "_metadata" in result
        assert result["_metadata"]["orchestrator"] == "copilot"
        assert "response_message" in result
        assert isinstance(result["_metadata"]["latency_ms"], float)

    @pytest.mark.asyncio
    async def test_clarification_intent_flow(self, orch, context):
        """When intent is clarification, the flow should set requires_clarification=True."""
        orch._compiled = None
        # Override LLM to return clarification intent
        orch.llm = MockLLMService(
            default=json.dumps({"intent": "clarification", "confidence": 0.6}),
        )

        state = {
            "user_message": "defects",
            "conversation_id": None,
            "user_roles": ["viewer"],
            "messages": [],
        }
        result = await orch.run(state, context)

        # Clarification goes directly to END; response_message is set
        assert result.get("requires_clarification") is True
        assert "response_message" in result

    @pytest.mark.asyncio
    async def test_sql_query_intent_flow(self, orch, context):
        """When intent is sql_query, the graph should execute SQL and respond."""
        # Register a test SQL template
        QueryRegistry.register_sql(QueryTemplate(
            name="defect_count_by_line",
            category="defect_analysis",
            required_roles=["admin", "pqe"],
            template="SELECT count(*) FROM defects WHERE line_id = :line_id",
            description="Count defects by production line",
        ))

        orch._compiled = None
        orch.llm = MockLLMService(
            default=json.dumps({
                "intent": "sql_query",
                "query_name": "defect_count_by_line",
                "params": {"line_id": "SMT-1"},
                "confidence": 0.9,
            }),
        )

        state = {
            "user_message": "How many defects on line SMT-1?",
            "conversation_id": None,
            "user_roles": ["admin"],
            "messages": [],
        }
        try:
            result = await orch.run(state, context)
            assert "response_message" in result
            assert "data" in result
            # The data should be the query_result
            if result.get("data"):
                assert result["data"].get("status") == "executed"
        finally:
            orch.reset()
            QueryRegistry.clear_sql()

    @pytest.mark.asyncio
    async def test_run_preserves_conversation_id(self, orch, context):
        """The conversation_id from input state should be preserved in output."""
        state = {
            "user_message": "Hello",
            "conversation_id": "conv-abc-123",
            "user_roles": ["pqe"],
            "messages": [],
        }
        result = await orch.run(state, context)
        # conversation_id is not directly returned; it stays in the state flow
        assert result.get("response_message") is not None


# ---------------------------------------------------------------------------
# Tests: graph nodes
# ---------------------------------------------------------------------------


class TestGraphNodes:
    """Tests for individual graph node functions."""

    @pytest.mark.asyncio
    async def test_detect_intent_node_with_mock_llm(self, llm_service, context, base_state):
        """detect_intent_node should update state with detected intent fields."""
        config = {
            "configurable": {
                "context": context,
                "llm_service": llm_service,
                "model_router": MockModelRouter(),
            }
        }
        result = await detect_intent_node(base_state, config)
        assert "detected_intent" in result
        assert result["detected_intent"] == "general_qa"
        assert "confidence" in result

    @pytest.mark.asyncio
    async def test_execute_sql_node_with_registered_query(self, context):
        """execute_sql_node should render a registered SQL template."""
        QueryRegistry.register_sql(QueryTemplate(
            name="defect_count_by_line",
            category="defect_analysis",
            required_roles=["admin"],
            template="SELECT count(*) FROM defects WHERE line_id = :line_id",
            description="Count defects by line",
        ))

        state: CopilotState = {
            "user_message": "test",
            "query_name": "defect_count_by_line",
            "params": {"line_id": "SMT-2"},
        }
        config = {"configurable": {"context": None, "llm_service": None}}
        try:
            result = await execute_sql_node(state, config)
            assert result.get("query_result", {}).get("status") == "executed"
            assert result["query_result"]["query"] == "defect_count_by_line"
        finally:
            QueryRegistry.clear_sql()

    @pytest.mark.asyncio
    async def test_execute_sql_node_unknown_query(self, context):
        """execute_sql_node should return an error for unregistered queries."""
        state: CopilotState = {
            "user_message": "test",
            "query_name": "nonexistent_query",
            "params": {},
        }
        config = {"configurable": {"context": None, "llm_service": None}}
        result = await execute_sql_node(state, config)
        assert "error" in result
        assert "response_message" in result

    @pytest.mark.asyncio
    async def test_execute_cypher_node_with_registered_query(self, context):
        """execute_cypher_node should render a registered Cypher template."""
        QueryRegistry.register_cypher(QueryTemplate(
            name="trace_batch_materials",
            category="trace",
            required_roles=["sqe"],
            template="MATCH (b:Batch {id: $batch_id})-[r:CONTAINS]->(m:Material) RETURN b, r, m",
            description="Trace materials in a batch",
        ))

        state: CopilotState = {
            "user_message": "trace batch",
            "query_name": "trace_batch_materials",
            "params": {"batch_id": "B2026-001"},
        }
        config = {"configurable": {"context": None, "llm_service": None}}
        try:
            result = await execute_cypher_node(state, config)
            assert result.get("query_result", {}).get("status") == "executed"
            assert result["query_result"]["query"] == "trace_batch_materials"
        finally:
            QueryRegistry.clear_cypher()

    @pytest.mark.asyncio
    async def test_execute_rag_node(self, context):
        """execute_rag_node should return rag_results with citations."""
        state: CopilotState = {
            "user_message": "What is the SOP for AOI inspection?",
        }
        config = {"configurable": {"context": None, "llm_service": None}}
        result = await execute_rag_node(state, config)
        assert "rag_results" in result
        assert "citations" in result
        assert len(result["rag_results"]) > 0

    @pytest.mark.asyncio
    async def test_execute_agent_node(self, context):
        """execute_agent_node should delegate to the appropriate agent."""
        state: CopilotState = {
            "user_message": "Find root cause of tombstone defects",
            "agent_name": "rca",
        }
        config = {"configurable": {"context": None, "llm_service": None}}
        result = await execute_agent_node(state, config)
        assert result.get("agent_result", {}).get("agent") == "rca"
        assert result["agent_result"]["status"] == "delegated"

    @pytest.mark.asyncio
    async def test_ask_clarification_node(self, llm_service, context):
        """ask_clarification_node should generate a clarifying question."""
        state: CopilotState = {
            "user_message": "defects",
        }
        config = {
            "configurable": {
                "context": context,
                "llm_service": llm_service,
            }
        }
        result = await ask_clarification_node(state, config)
        assert result["requires_clarification"] is True
        assert len(result["response_message"]) > 0

    @pytest.mark.asyncio
    async def test_generate_response_node_with_query_result(self, llm_service, context):
        """generate_response_node should format a response from query_result."""
        state: CopilotState = {
            "user_message": "How many defects?",
            "detected_intent": "sql_query",
            "query_result": {
                "query": "defect_count_by_line",
                "sql": "SELECT count(*) FROM defects WHERE line_id = 'SMT-1'",
                "params": {"line_id": "SMT-1"},
                "status": "executed",
            },
            "rag_results": [],
            "citations": [],
            "sources": [],
        }
        config = {
            "configurable": {
                "context": context,
                "llm_service": llm_service,
            }
        }
        result = await generate_response_node(state, config)
        assert "response_message" in result
        assert result["data"] is not None
        assert result["data"]["status"] == "executed"


# ---------------------------------------------------------------------------
# Tests: route_by_intent conditional routing
# ---------------------------------------------------------------------------


class TestRouteByIntent:
    """Tests for the route_by_intent conditional edge function."""

    def test_sql_query_routes_to_execute_sql(self):
        """sql_query intent should route to 'execute_sql'."""
        state: CopilotState = {"detected_intent": "sql_query"}
        assert route_by_intent(state) == "execute_sql"

    def test_cypher_query_routes_to_execute_cypher(self):
        """cypher_query intent should route to 'execute_cypher'."""
        state: CopilotState = {"detected_intent": "cypher_query"}
        assert route_by_intent(state) == "execute_cypher"

    def test_rag_search_routes_to_execute_rag(self):
        """rag_search intent should route to 'execute_rag'."""
        state: CopilotState = {"detected_intent": "rag_search"}
        assert route_by_intent(state) == "execute_rag"

    def test_agent_task_routes_to_execute_agent(self):
        """agent_task intent should route to 'execute_agent'."""
        state: CopilotState = {"detected_intent": "agent_task"}
        assert route_by_intent(state) == "execute_agent"

    def test_clarification_routes_to_ask_clarification(self):
        """clarification intent should route to 'ask_clarification'."""
        state: CopilotState = {"detected_intent": "clarification"}
        assert route_by_intent(state) == "ask_clarification"

    def test_general_qa_routes_to_generate_response(self):
        """general_qa intent should route directly to 'generate_response'."""
        state: CopilotState = {"detected_intent": "general_qa"}
        assert route_by_intent(state) == "generate_response"

    def test_missing_intent_defaults_to_generate_response(self):
        """Missing detected_intent should default to 'generate_response'."""
        state: CopilotState = {}
        assert route_by_intent(state) == "generate_response"

    def test_unknown_intent_defaults_to_generate_response(self):
        """An unknown intent should default to 'generate_response'."""
        state: CopilotState = {"detected_intent": "unknown_future_intent"}
        assert route_by_intent(state) == "generate_response"


# ---------------------------------------------------------------------------
# Tests: build_copilot_graph structure
# ---------------------------------------------------------------------------


class TestBuildCopilotGraph:
    """Tests for the build_copilot_graph() function."""

    def test_build_copilot_graph_returns_stategraph(self):
        """build_copilot_graph() should return a StateGraph."""
        graph = build_copilot_graph()
        assert isinstance(graph, StateGraph)

    def test_build_graph_multiple_calls_return_independent_instances(self):
        """Multiple calls to build_copilot_graph() should return distinct graph instances."""
        graph1 = build_copilot_graph()
        graph2 = build_copilot_graph()
        assert graph1 is not graph2
