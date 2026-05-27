"""tests/unit/test_orchestrators/test_base.py — tests for BaseOrchestrator"""
import pytest
from typing import TypedDict

from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END

from orchestrators.base import BaseOrchestrator
from tools.registry import ToolExecutionContext
from domain.quality.enums import UserRole


class MockLLMService:
    async def chat(self, model, messages, **kwargs):
        return "mock response"


class MockModelRouter:
    @staticmethod
    def route(intent):
        from services.model_router import ModelTarget
        return ModelTarget("deepseek-chat", 2000)


class OrchState(TypedDict):
    input_value: str
    output_value: str


class MinimalOrchestrator(BaseOrchestrator):
    @property
    def name(self) -> str:
        return "test_minimal"

    def build_graph(self):
        async def process_node(state: OrchState, config: RunnableConfig) -> dict:
            ctx = config["configurable"]["context"]
            return {"output_value": f"processed:{state['input_value']}:factory={ctx.factory_id}"}

        graph = StateGraph(OrchState)
        graph.add_node("process", process_node)
        graph.set_entry_point("process")
        graph.add_edge("process", END)
        return graph


class IncompleteOrchestratorNoName(BaseOrchestrator):
    def build_graph(self):
        graph = StateGraph(OrchState)
        graph.add_node("nop", lambda state: state)
        graph.set_entry_point("nop")
        graph.add_edge("nop", END)
        return graph


class IncompleteOrchestratorNoBuildGraph(BaseOrchestrator):
    @property
    def name(self) -> str:
        return "incomplete_no_build"


@pytest.fixture
def llm_service():
    return MockLLMService()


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
    return MinimalOrchestrator(llm_service=llm_service, model_router=model_router)


class TestBaseOrchestrator:
    """Tests for BaseOrchestrator."""

    def test_name_property(self, orch):
        """Verify .name returns the subclass-defined value."""
        assert orch.name == "test_minimal"

    def test_build_graph_returns_state_graph(self, orch):
        """Verify build_graph() returns a StateGraph instance."""
        graph = orch.build_graph()
        assert isinstance(graph, StateGraph)

    @pytest.mark.asyncio
    async def test_run_includes_metadata(self, orch, context):
        """run() result contains _metadata with required keys."""
        state = {"input_value": "hello", "output_value": ""}
        result = await orch.run(state, context)
        assert "_metadata" in result
        assert result["_metadata"]["orchestrator"] == "test_minimal"
        assert isinstance(result["_metadata"]["latency_ms"], float)
        assert isinstance(result["_metadata"]["run_id"], str)
        assert len(result["_metadata"]["run_id"]) > 0

    @pytest.mark.asyncio
    async def test_run_passes_context_to_nodes(self, orch, context):
        """run() passes factory_id through config to nodes."""
        state = {"input_value": "hello", "output_value": ""}
        result = await orch.run(state, context)
        assert result["output_value"] == "processed:hello:factory=lonhua"

    @pytest.mark.asyncio
    async def test_run_compiles_only_once(self, orch, context):
        """Calling run() twice does not re-compile (verify _compiled is cached)."""
        state = {"input_value": "a", "output_value": ""}
        await orch.run(state, context)
        compiled_first = orch._compiled
        assert compiled_first is not None

        await orch.run(state, context)
        compiled_second = orch._compiled
        assert compiled_second is compiled_first

    def test_reset_clears_compiled(self, orch, context):
        """reset() clears graph and _compiled."""
        import asyncio
        state = {"input_value": "a", "output_value": ""}
        asyncio.run(orch.run(state, context))

        assert orch.graph is not None
        assert orch._compiled is not None

        orch.reset()

        assert orch.graph is None
        assert orch._compiled is None

    def test_not_implemented_name_raises(self, llm_service, model_router):
        """Subclass without name property raises NotImplementedError on access."""
        bad = IncompleteOrchestratorNoName(
            llm_service=llm_service, model_router=model_router
        )
        with pytest.raises(NotImplementedError):
            _ = bad.name

    def test_not_implemented_build_graph_raises(self, llm_service, model_router, context):
        """Subclass without build_graph raises NotImplementedError on run()."""
        import asyncio
        bad = IncompleteOrchestratorNoBuildGraph(
            llm_service=llm_service, model_router=model_router
        )
        state = {"input_value": "a", "output_value": ""}
        with pytest.raises(NotImplementedError):
            asyncio.run(bad.run(state, context))

    @pytest.mark.asyncio
    async def test_run_with_different_contexts(self, orch):
        """Two runs with different ToolExecutionContext produce different results."""
        ctx_a = ToolExecutionContext(
            user_id="user_a",
            factory_id="factory_a",
            user_roles=[UserRole.ADMIN],
        )
        ctx_b = ToolExecutionContext(
            user_id="user_b",
            factory_id="factory_b",
            user_roles=[UserRole.QUALITY_SUPERVISOR],
        )
        state = {"input_value": "x", "output_value": ""}

        result_a = await orch.run(state, ctx_a)
        result_b = await orch.run(state, ctx_b)

        assert result_a["output_value"] == "processed:x:factory=factory_a"
        assert result_b["output_value"] == "processed:x:factory=factory_b"
        assert result_a["_metadata"]["run_id"] != result_b["_metadata"]["run_id"]
